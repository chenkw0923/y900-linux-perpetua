# Y900 (TB522FU) → linux-perpetua 移植验证报告

生成时间：2026-12-15
目标设备：联想拯救者 Y900 13 寸平板（TB522FU，骁龙 8 至尊 SM8750）
基线内核：`denialwm/linux-perpetua` `perpetua/v7.3`（Linux 7.3.7）
参考内核（reference）：`arkylin/y900-linux` `y900/diag-7.3`（Linux 7.3.0，诊断阶段）

> **交接说明**：本文件是「做了什么」的验证报告。若要接手继续移植，请从
> **[AGENT_HANDOFF.md](AGENT_HANDOFF.md)** 开始，它链接了完整 SOP、脚本和安全规则。

---

## 一、直接结论

**fork + 编译这条路技术上走得通，我已经在沙箱里实际跑通了。** 但编译成功只证明
「代码能构建」，**不等于内核刷到你的平板上能点亮**——因为 Perpetua 的设备树
handoff 需要从真机 stock 系统提取参数，而我没有你的机器，无法完成这一步验证。

一句话：**编译这关过了，真机适配这关必须你参与。**

---

## 二、我实际做了什么（全部在沙箱真实执行）

| 步骤 | 结果 |
|---|---|
| 完整克隆 `linux-perpetua@perpetua/v7.3`（Linux 7.3.7） | ✅ 2.1 GB |
| 装编译工具链（clang 18 / lld / flex / bison） | ✅ |
| 建 fork 分支 `y900-port` | ✅ |
| 把 reference 的面板驱动（NT36536e）patch 套到 7.3.7 | ✅ 干净应用 |
| 把 reference 的背光驱动（KTZ8869 双背光）patch 套到 7.3.7 | ✅ 干净应用 |
| 移植 Y900 设备树 + regulator dtsi（269 + 489 行） | ✅ |
| 把自制 DTB 机制改写成 Perpetua 的 `fdt-handoff` 格式 | ⚠️ 值待真机验证 |
| 补面板/背光 binding 的 compatible | ✅ |
| `devices/config y900` 生成配置 | ✅ 关键选项全部生效 |
| 编译设备树 `sm8750-lenovo-y900.dtb` | ✅ 142 KB |
| 完整编译 `Image + modules` | ✅ `BUILD_EXIT=0`，Image 41 MB，949 个模块，耗时约 19 分钟 |
| 确认内置 DTB 编进 Image | ✅ 在 Image 中搜到字符串 `Lenovo Y900 (TB522FU)` |

版本号对比很关键：reference 是 7.3.0，Perpetua 是 7.3.7，**同系列**，所以
两个核心驱动 patch 才能不做任何改动就套上——这是移植可行的最强证据。

**编译这一步已经 100% 验证通过**：产出的 `Image-y900-7.3.7` 是一个真实可刷的
arm64 内核镜像，设备树已内置。但它能不能在你的平板上点亮，取决于第五节的
真机 handoff 数据——这部分我无法代劳。

---

## 三、为什么"编译过了"还不等于"能用"

Perpetua 的启动机制（README 原文）：内核内置自己的设备树，靠 `/chosen/fdt-handoff`
节点识别并接管 bootloader 传来的树。handoff 需要这几个**必须从真机提取**的值：

| handoff 字段 | 作用 | 我目前的值 | 状态 |
|---|---|---|---|
| `stock-compatible` | 匹配 bootloader 树的 root compatible | `"lenovo,y900", "qcom,sm8750"` | ⚠️ 从 reference DTS 推断，未验证 |
| `stock-bootargs` | 用 bootargs 里的 token 认出这台设备 | `"y900"` | ⚠️ 占位符，大概率不对 |
| `keep-initrd` | 是否沿用 bootloader 的 ramdisk | 开 | ⚠️ 需确认 GKI 布局 |

如果这些值不对，内核启动时不会切换到内置树，会直接用 bootloader 的 vendor 树启动，
结果就是：要么起不来，要么起来但驱动全不匹配（屏幕电光但触控/网络全无）。

官方的 `devices/handoff/test` 工具能离线验证这些值，但它需要**真机 stock 系统的
设备树**作为输入——这正是缺的一环。

---

## 四、硬件支持现状（feature matrix）

以下来自 reference 诊断内核的实际状态，也是你移植后短期内能期望的：

| 功能 | 状态 | 说明 |
|---|---|---|
| 显示（3840×2560 双 DSI） | ✅ reference 已点亮 | NT36536e 面板 + KTZ8869 双背光驱动已移植 |
| UFS 存储 | ✅ reference 可用 | MCQ / ESI 已在设备树接好 |
| USB（外设模式） | ✅ reference 可用 | 仅 peripheral/high-speed |
| 触控 / 手写笔 | ❌ 未做 | 设备树里完全没有 |
| Wi-Fi / 蓝牙 | ❌ 未做 | 设备树里没有（需 ath12k 等 + 板地址） |
| 音频 / 扬声器 | ❌ 未做 | remoteproc_adsp/cdsp 仍 disabled |
| 充电 / 电池 | ❌ 未做 | 无 fuel gauge / charger 节点 |
| 摄像头 / 传感器 | ❌ 未做 | 无 |
| 休眠唤醒 | ❌ 未做 | |
| 基带 / 电话短信 | ❌ 未做 | remoteproc_mpss disabled |

**现实预期**：就算编译出的内核真机点亮，最初你也只会得到一个「能显示、能读 UFS」
的裸系统，离「能当平板日常用」还隔着整套 bring-up。

---

## 五、要继续推进，你必须提供的数据（Step 0 survey）

官方 add-device 流程强制要求先建立恢复路径，"没有恢复路径就停下"。请准备：

1. **恢复路径确认**
   - 这台平板能否进 bootloader/fastboot？按键组合或命令是什么？
   - 哪个槽位保持 stock 不动作为救命槽？（A/B 槽）
   - bootloader 是否已解锁？

2. **启动链分区备份**（每分区读回 + SHA-256 校验）
   - `boot`、`init_boot`、`vendor_boot`、`dtbo`、`vbmeta` 的完整镜像 + 大小 + SHA-256

3. **bootloader 原始设备树**
   - 在 stock Android 启动后抓取 `adb shell cat /sys/firmware/fdt`，导出成 `.dtb`
   - 这是验证 handoff 值的唯一依据，缺它无法继续

4. **参考内核的精确基线**
   - reference 内核的 `git describe`、完整 delta patch、`.config`、加载的模块列表

5. **内核物理地址范围**
   - 任意能启动的 Linux 下 `cat /proc/iomem` 里 "Kernel code" 到 "Kernel data" 段

> 安全红线：整个流程不得改 active slot、不得写 vbmeta/dtbo/vendor_boot/bootloader/
> firmware 分区、不得回锁 bootloader。每次只写一个分区，且写前必须确认能恢复。

---

## 六、交付物与用法

| 文件 | 用途 |
|---|---|
| `README.md` | 本报告 |
| `y900-port.patch` | 全部移植改动，可应用到 `perpetua/v7.3` 复现 |
| `Image-y900-7.3.7` | 编译产物的内核镜像（41 MB，内置 DTB）——**仅供验证编译，勿直接刷主力机** |
| `sm8750-lenovo-y900.dtb` | 单独的设备树（140 KB，便于检查） |
| `build-summary.txt` | 编译结果摘要 |

复现步骤：

```bash
git clone -b perpetua/v7.3 https://github.com/denialwm/linux-perpetua.git
cd linux-perpetua
git checkout -b y900-port
git apply /path/to/y900-port.patch
ARCH=arm64 LLVM=1 devices/config y900 ../build-y900
make ARCH=arm64 LLVM=1 O=../build-y900 Image modules dtbs
```

**下一步取决于你**：如果要把这台 Y900 真正做成能用的 Linux 平板，请按第五节
提供第 1–3 项数据（尤其是 stock 的 `/sys/firmware/fdt`），我才能把 handoff 值
坐实、跑通 `devices/handoff/test`，然后打包出可真机刷测的 boot.img。

在那之前，请**不要**把当前编译出的 boot.img 刷进你的主力平板——handoff 值未验证，
有起不来或驱动错配的风险。
