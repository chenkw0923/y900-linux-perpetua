# Y900 (TB522FU) → linux-perpetua

> 来源 / Upstream: **[denialwm/linux-perpetua](https://github.com/denialwm/linux-perpetua)** (`perpetua/v7.3`, Linux 7.3.7)  
> 状态：**handoff 已坐实并通过验证；尚未真机刷测；Bootloader 未解锁。**

这是一个进行中的移植项目：把联想拯救者 Y900 13（TB522FU，SM8750）适配到
[denialwm/linux-perpetua](https://github.com/denialwm/linux-perpetua)。本仓库只放文档、源码 patch、
脚本和验证结果；**不含厂商镜像、固件、校准数据或任何个人标识信息**。

## 当前进度

| 项目 | 状态 |
|---|---|
| 基于 `perpetua/v7.3` 建 `y900-port` fork | ✅ 完成 |
| 面板 NT36536e + 双背光 KTZ8869 驱动移植 | ✅ 完成（patch 干净套用，编译通过） |
| 设备树 / regulator / binding / `devices/y900` | ✅ 完成 |
| 完整内核编译（原沙箱） | ✅ `BUILD_EXIT=0`，Image 41 MB + 949 模块 |
| `/chosen/fdt-handoff` 三要素坐实 | ✅ 真机 stock.dtb：`stock-compatible = "qcom,sun-qrd"`、`keep-initrd` |
| `devices/handoff/test` 三组用例 | ✅ 0 / 2 / 2 全过 |
| 验证后的 DTB 注入预编译 Image | ✅ 生成 `Image-y900-7.3.7.handoff`，镜像内属性已校验 |
| boot.img 本地打包 | ✅ 已生成并校验 AVB digest；**仅本机，未刷入** |
| 完整重编 + `devices/check` | ⚠️ 本机源码/工具链下载受限，待完成 |
| 真机刷测 | ❌ 未做（Bootloader 未解锁、用户数据未备份） |
| 触控 / 笔 / Wi-Fi / 蓝牙 / 音频 / 充电 / 相机 / 休眠 | ❌ 未移植 |

## 目录导航

- `ABOUT.md` — 项目来源、设备、进度与数据边界
- `y900-port.handoff.patch` — 坐实 handoff 后的移植 patch（基于上游 `perpetua/v7.3`）
- `SOP.md` / `AGENT_HANDOFF.md` / `CURRENT_STATE.md` — 原始交接文档
- `STATUS_UPDATE.md` — handoff 坐实后的增量状态
- `handoff-data/RESOLVED_HANDOFF.md` — 真机 handoff 值解析
- `handoff-data/HANDOFF_TEST_RESULTS.txt` — `devices/handoff/test` 三组结果
- `handoff-data/core/stock.dtb` — 真机 bootloader 设备树（已确认无个人标识）
- `handoff-data/HARDWARE_NOTES_PUBLIC.md` — 硬件信息与复现边界
- `scripts/` — DTB 解析、注入、boot 打包、公开包生成脚本
- `FLASH_RUNBOOK.md` — 刷测/回退预案（**仅在备份并授权后执行**）
- `SAFETY.md` / `BOOTIMG_BUILD_REPORT.md` / `PUBLIC_README.md` — 安全红线与构建记录
- `README_ORIGINAL.md` — 原始验证报告（历史记录）

## 复现当前阶段

```bash
git clone -b perpetua/v7.3 https://github.com/denialwm/linux-perpetua.git
cd linux-perpetua
git checkout -b y900-port
git apply /path/to/y900-port.handoff.patch
ARCH=arm64 LLVM=1 devices/config y900 ../build-y900
make ARCH=arm64 LLVM=1 O=../build-y900 -j$(nproc) Image modules dtbs
```

用你自己的设备提取 `/sys/firmware/fdt` 后，按 `SOP.md` 第 5–6 步跑
`scripts/parse-dtb-python.py`（或 `parse-stock-dtb.sh`）与 `devices/handoff/test`。
打包使用 `scripts/package-boot.sh` / `scripts/inject-dtb.py`，详见 `BOOTIMG_BUILD_REPORT.md`。

> 注意：完整重编与 `devices/check` 在本机未完成；当前 Image 是在原沙箱预编译产物上做 DTB 注入得到的，
> 已通过离线 handoff 验证，但**未经真机启动验证**。

## 安全与数据边界

- **未解锁 Bootloader 不能刷入**，即使写入也会被 AVB 拦截；不要尝试绕过。
- 需要测试时：先备份用户数据 → 官方解锁（通常会清空数据）→ 只写 `boot` 分区 → 异常时用 stock boot 回退。
- **不要回锁 Bootloader**，不要写 `vbmeta` / `dtbo` / `vendor_boot` / `init_boot` / `persist` 等分区。
- 固件与校准数据请从各自设备只读提取；不要公开分发。

## 来源与许可

内核基线来自 **[denialwm/linux-perpetua](https://github.com/denialwm/linux-perpetua)**，遵循其 GPL-2.0 许可。
面板/背光驱动参考 `arkylin/y900-linux`（`y900/diag-7.3`），仅移植源码，不含其二进制。
感谢上游项目与参考内核作者。
