# SOP — Y900 移植标准作业流程

本文件假设在 Linux x86_64 机器上操作，LLVM 工具链可用。每一步都有验证检查点。

---

## 阶段 A：从零复现编译（若沙箱产物丢失/换机器）

### A1. 准备工具链
```bash
sudo apt-get update
sudo apt-get install -y clang lld llvm flex bison bc libssl-dev
# 验证
clang --version | head -1     # 需 clang >= 14
flex --version; bison --version
```

### A2. 获取源码并建 fork 分支
```bash
git clone -b perpetua/v7.3 https://github.com/denialwm/linux-perpetua.git
cd linux-perpetua
git checkout -b y900-port
```

### A3. 应用移植 patch
```bash
git apply /path/to/y900-port.patch
# 验证：应看到 8 个文件改动
git status --short
```
patch 包含：2 个 binding、2 个驱动、2 个 dts/dtsi、devices/y900/device、kernel.config。

### A4. 生成配置
```bash
ARCH=arm64 LLVM=1 devices/config y900 ../build-y900
# 验证关键选项
grep -E 'CONFIG_BUILTIN_DTB_NAME|CONFIG_DRM_PANEL_NOVATEK_NT36536|CONFIG_BACKLIGHT_KTZ8866' \
  ../build-y900/.config
# 期望：CONFIG_BUILTIN_DTB_NAME="qcom/sm8750-lenovo-y900" 等
```
> 注：`DEBUG_INFO_BTF is n` / `SCHED_CLASS_EXT is n` 两个 warning 是上游 fragment
> 的既有依赖问题，非本设备引入，可忽略。

### A5. 编译
```bash
ARCH=arm64 LLVM=1 make O=../build-y900 -j$(nproc) Image modules
# 参考耗时：19 分钟（8 核），产出 Image 41MB + 949 模块
```
成功标志：日志末尾 `BUILD_EXIT=0`（若用脚本）或 make 正常返回 0。

### A6. 验证内置 DTB
```bash
strings ../build-y900/arch/arm64/boot/Image | grep -m1 "Lenovo Y900"
# 期望输出：,Lenovo Y900 (TB522FU)
```

---

## 阶段 B：坐实 fdt-handoff（需要真机数据）

### B1. 放入真机数据
把用户提取的 `core/` 目录放到本工作区的 `handoff-data/core/`（见 handoff-data/README.md）。

### B2. 解析 stock 设备树
```bash
scripts/parse-stock-dtb.sh handoff-data/core/stock.dtb
```
脚本输出三项：
- `STOCK_COMPATIBLE`：root compatible
- `STOCK_MODEL`：root model
- `STOCK_BOOTARGS`：/chosen/bootargs（取一个能唯一识别设备的 token）

同时从 `iomem.txt` 取内核物理地址：
```bash
grep -E 'Kernel code|Kernel data' handoff-data/core/iomem.txt
```

### B3. 改写 DTS 的 handoff 节点
编辑 `arch/arm64/boot/dts/qcom/sm8750-lenovo-y900.dts`：
```dts
chosen {
    bootargs = "rdinit=/init console=tty0 panic=0 loglevel=7 log_buf_len=2M bootconfig mem_sleep_default=s2idle";
    fdt-handoff {
        stock-compatible = <B2 输出的 compatible>;
        stock-bootargs = "<B2 输出的 token>";
        keep-initrd;
    };
};
```
> 若 stock 树没有 initrd 或布局不同，按 reference 的 GKI 布局调整 keep-initrd。

### B4. 重新编译
```bash
scripts/build.sh        # 或重跑 A4+A5
```

### B5. 跑 handoff 测试（三组用例，全过才能继续）
```bash
BUILTIN=../build-y900/arch/arm64/boot/dts/qcom/sm8750-lenovo-y900.dtb
STOCK=handoff-data/core/stock.dtb
KSTART=<B2 的 Kernel code 起始>
KEND=<B2 的 Kernel data 结束>

# 1) 本设备配对 → 必须 exit 0
devices/handoff/test $BUILTIN $STOCK $KSTART $KEND
# 2) 本设备 dtb + 其它设备 stock 树 → 必须 exit 2
# 3) 其它设备 dtb + 本设备 stock 树 → 必须 exit 2
```
任何一组不符预期，回到 B2/B3 检查 compatible 和 bootargs token。

### B6. 跑 devices/check
```bash
pip install dtschema  # 若未装
devices/check y900 ../build-y900 <BASE_COMMIT>
```
BASE 是加入 y900 之前的那个提交。check 会验证 binding/handoff/内置树一致性。

---

## 阶段 C：打包 boot.img

### C1. 从真机取 stock boot.img / init_boot.img
```bash
# 在真机 root shell（参考 handoff-data/README.md）
# 从 byname.txt 找到 boot / init_boot 的节点，例如：
dd if=/dev/block/by-name/boot of=/sdcard/boot.img
dd if=/dev/block/by-name/init_boot of=/sdcard/init_boot.img
# 拉到电脑
adb pull /sdcard/boot.img .
adb pull /sdcard/init_boot.img .
```

### C2. 打包
```bash
scripts/package-boot.sh stock/boot.img \
  ../build-y900/arch/arm64/boot/Image boot.img
```
底层调用：`devices/boot/android-gki boot stock/boot.img <Image> boot.img`
它会保留 stock 镜像的 header 和 AVB 属性。

### C3. 校验产物
```bash
# 脚本会打印 boot.img 大小和 SHA-256，记录到报告
sha256sum boot.img
```

---

## 阶段 D：真机刷测（必须真机在环）

> ⚠️ 刷机前反复确认 SAFETY.md 的红线。先备份原厂 boot/init_boot。

```bash
# 1. 确认解锁状态和活动槽（不要改槽位！）
fastboot getvar unlocked        # 必须 yes
fastboot getvar current-slot

# 2. 一次只写一个分区，先写 init_boot（若 ramdisk 变了）
fastboot flash init_boot init_boot.img
fastboot flash boot boot.img    # 只写 boot，替换内核

# 3. 启动并抓取日志
fastboot reboot
# 起来后验证
adb shell uname -r
adb shell cat /sys/firmware/devicetree/base/chosen/linux,fdt-handoff  # 应存在且为空
adb shell dmesg | grep -i y900
```

**成功标志**：
1. 系统进到 userspace（SSH/串口/ADB 任一）
2. `uname -r` 显示 7.3.7-perpetua
3. `/chosen/linux,fdt-handoff` 属性存在（证明内置树被采用）

**失败处理**：不要反复乱刷。按 reference 内核的 recovery 路径回到 stock，
离线用 `devices/handoff/test`、`pstore`、`earlycon` 分析，修正 import。

---

## 阶段 E：逐项 bring-up（长期）

按 HARDWARE_MATRIX.md 的优先级，一次只修一个功能：
1. 显示/存储（reference 已验证）→ 2. 充电（没电什么都白搭）→
3. 触控 → 4. Wi-Fi → 5. 蓝牙 → 6. 音频 → 7. 笔 → 8. 相机 → 9. 休眠。

每项都要：复现问题 → 找上游 fix 或重写 reference 的 fix → 编译 → 真机验证 → 记录。
遵循 add-device skill 的三步法：**import missing → boot as is → fix only what's broken**。
