# AGENT HANDOFF — Y900 (TB522FU) 主线 Linux 移植

> 交接时间：2026-12-15 22:41 GMT+8
> 接手方：另一个 agent / 换一台机器继续
> 目标：把联想拯救者 Y900 13（TB522FU，SM8750）移植到 `denialwm/linux-perpetua`，
> 最终产出可真机刷测的 boot.img。

---

## 0. 给接手 agent 的第一句话

**编译已经跑通了（Image 41MB + 949 模块，BUILD_EXIT=0），但还不能刷机。**
唯一阻塞点是 `fdt-handoff` 的三个值目前是**占位符**，必须用真机提取的 stock 设备树
坐实并跑通 `devices/handoff/test`，才能打包 boot.img。真机数据正在提取中
（stock.dtb 916KB 已提取成功，尚未上传到本工作区）。

接手后先读 [CURRENT_STATE.md](CURRENT_STATE.md) 掌握精确状态，再按 [SOP.md](SOP.md) 执行。

---

## 1. 文件导航（交接包结构）

```
y900-perpetua-port/
├── AGENT_HANDOFF.md          ← 本文件，总入口
├── CURRENT_STATE.md          ← 精确状态：已完成/未完成/阻塞点/产物清单
├── SOP.md                    ← 标准作业流程：从零复现的完整命令序列
├── HARDWARE_MATRIX.md        ← 硬件支持现状 + 每块的 bring-up 依赖
├── SAFETY.md                 ← 安全红线（必读，刷机前）
├── y900-port.patch           ← 全部源码改动（8 个文件），可应用到 perpetua/v7.3
├── Image-y900-7.3.7          ← 已编译内核镜像（41MB，内置 DTB）——仅验证用
├── sm8750-lenovo-y900.dtb    ← 已编译设备树（140KB，便于检查）
├── build-summary.txt         ← 编译结果摘要
├── handoff-data/             ← 真机提取的数据（待填入）
│   └── README.md             ← 需要哪些文件、放在哪、怎么解析
└── scripts/                  ← 可执行的辅助脚本
    ├── apply-port.sh         ← 在 Perpetua 源码上应用移植 patch
    ├── build.sh              ← 完整编译（config + Image + modules + dtbs）
    ├── parse-stock-dtb.sh    ← 从 stock.dtb 解析 handoff 三要素
    └── package-boot.sh       ← 填好 handoff 后打包 boot.img
```

---

## 2. 关键事实速查

| 项 | 值 |
|---|---|
| 设备 | 联想拯救者 Y900 13 寸平板，TB522FU，SM8750（骁龙 8 至尊） |
| 目标内核树 | `denialwm/linux-perpetua`，分支 `perpetua/v7.3`，Linux 7.3.7 |
| reference 内核 | `arkylin/y900-linux`，分支 `y900/diag-7.3`，Linux 7.3.0（诊断阶段） |
| fork 分支名 | `y900-port`（在沙箱的 `lp-full` 克隆里） |
| 设备代号 | `y900` |
| 构建工具链 | LLVM=1（clang 18 + lld），需 flex/bison/bc |
| 关键驱动 | NT36536e 面板 + KTZ8869 双背光（已从 reference 移植，patch 干净套用） |
| 已点亮（reference） | 显示 3840×2560 双 DSI、UFS、USB 外设 |
| 未 bring-up | 触控、手写笔、Wi-Fi、蓝牙、音频、充电、电池、摄像头、休眠、基带 |

---

## 3. 当前阻塞点（唯一）

`arch/arm64/boot/dts/qcom/sm8750-lenovo-y900.dts` 里的 `/chosen/fdt-handoff`：

```dts
fdt-handoff {
    stock-compatible = "lenovo,y900", "qcom,sm8750";   /* ⚠️ 推断值 */
    stock-bootargs = "y900";                            /* ⚠️ 占位符，大概率不对 */
    keep-initrd;                                        /* ⚠️ 需确认 */
};
```

这三个值错一个，内核启动时就不会切换到内置树，结果是起不来或驱动全错配。
必须用真机 stock 设备树（`/sys/firmware/fdt`）坐实，并跑：
```
devices/handoff/test BUILTIN.dtb STOCK.dtb KERNEL_START KERNEL_END
```
三组用例全过，才能进入打包刷机阶段。详见 [SOP.md](SOP.md) 第 6 步。

---

## 4. 接手检查清单（按顺序）

- [ ] 读 `CURRENT_STATE.md`，核对沙箱产物是否还在（若换机器，用 patch 重建）
- [ ] 读 `SAFETY.md`，确认理解所有红线
- [ ] 把真机提取的 `handoff-data/*` 放入对应目录（见 `handoff-data/README.md`）
- [ ] 跑 `scripts/parse-stock-dtb.sh`，得到真实 handoff 三要素
- [ ] 按 `SOP.md` 第 5 步改写 DTS 的 fdt-handoff 节点
- [ ] 跑 `scripts/build.sh` 重新编译
- [ ] 跑 `devices/handoff/test` 三组用例，全过才能继续
- [ ] 跑 `devices/check y900 OBJDIR BASE`
- [ ] 用真机 stock boot.img 跑 `scripts/package-boot.sh` 打包
- [ ] 按 `SAFETY.md` 的刷机流程操作真机

---

## 5. 重要边界（不要越界）

1. **编译通过 ≠ 能点亮**。当前 Image 只是证明代码能构建，handoff 未验证前禁止刷主力机。
2. **驱动代码与固件数据分离**：驱动从 reference/上游内核来（已在 patch 里）；
   fingerprint/相机/蓝牙的**固件与校准数据**只能从真机提取，不能凭空造。
3. **agent 不能替代真机**：handoff 验证、刷机、逐项 bring-up 必须有真机在环。
4. **不要回锁 bootloader**，不要写 vbmeta/dtbo/vendor_boot/bootloader/firmware 分区。
