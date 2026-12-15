# 状态更新 — 2026-12-15 23:10 GMT+8

> 这是对 `CURRENT_STATE.md` / `AGENT_HANDOFF.md` 的增量更新。原始快照保留不动。

## 已完成：handoff 阻塞点解除 ✅

- 真机 `y900-survey.tar.gz` 已上传并解包；`core/*` 已放入 `handoff-data/core/`。
- 从 `stock.dtb` 解析出真机 root compatible：`qcom,sun-qrd`（原占位 `lenovo,y900` 是错的）。
- 使用 Perpetua 上游 `devices/handoff/test`（原始 `fdt-handoff.c` + shim + libfdt）跑完三组用例：
  - 本设备配对 → `EXIT=0`，输出 `ready: the kernel boots its built-in tree`；
  - 其它设备 stock 树 → `EXIT=2`；
  - 其它设备内置树 + 本设备 stock 树 → `EXIT=2`。
  详细输出见 `handoff-data/HANDOFF_TEST_RESULTS.txt`。
- 最终 handoff 配置：`stock-compatible = "qcom,sun-qrd"; keep-initrd;`
  （`stock-bootargs` / `stock-model` 省略，理由见 `handoff-data/RESOLVED_HANDOFF.md`）。
- 已生成 `y900-port.handoff.patch`（hunk 已校验可应用），以及
  `handoff-data/y900-builtin.final.dtb`（142,679 B，与原 Image 槽位等长）。
- 已把验证后的 DTB 原位注入预编译 Image，生成
  `Image-y900-7.3.7.handoff`（SHA-256 `27771906afd930631d313614505e6c5f14bef6634ba042bb0b329225993d8a04`），
  并验证镜像内 embedded DTB 的 handoff 属性正确。

## 已完成的只读安全准备 ✅

- 活动槽 `_a`；`boot_a`、`boot_b`、`init_boot_a`、`init_boot_b` 四个分区均已只读备份到
  `stock-images/`，二次回读逐字节一致，SHA-256 见 `stock-images/SHA256SUMS.txt`。
- 只读硬件盘点见 `handoff-data/HARDWARE_READONLY_SURVEY.txt`：
  - 电池 73%，正在充电（USB PD 5V/3A），当前电量足够一次测试+恢复；
  - 显示 `card0-DSI-1`，8 个 SDE CRTC；
  - 触控为 `NVTCapacitiveTouchScreen`（10 点，25600×38400），手写笔为
    `NVTCapacitivePen` / `Lenovo Tab Pen Pro 2`，音频卡 `sun-qrd-sku2-snd-card`；
  - Wi-Fi 已连接（Wi-Fi 6/11ax，MAC 见盘点文件，本地保存，勿公开）。

## 未完成 / 阻塞 ⚠️

| 项 | 状态 | 说明 |
|---|---|---|
| 完整源码重编 | 未完成 | 本机 GitHub 克隆与 LLVM 工具链下载极慢，改用已编译 Image 原位注入 DTB |
| `devices/check y900` | 未跑 | 依赖完整源码树 |
| boot.img 打包 | ✅ 已完成（仅本机） | `boot-y900-7.3.7.handoff.img`，SHA-256 `91150cf5...cb39d`；详见 `BOOTIMG_BUILD_REPORT.md`；未推送到平板 |
| 真机刷测 | **禁止执行** | 用户明确要求：未完成数据备份前不刷机、不写分区、不改槽位、不回锁 |

## 红线（用户本次明确追加）

在用户完成数据备份并明确授权前：
- 不执行 `fastboot flash`、`dd` 写入、`adb reboot bootloader`、`fastboot set_active`、
  `fastboot oem lock` 等任何会改变平板状态或数据的操作；
- 仅做只读检测与本机文件生成/分析。
