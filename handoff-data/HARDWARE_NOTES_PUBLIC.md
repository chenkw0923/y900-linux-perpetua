# 公开版硬件与复现说明（已脱敏）

## 1. 当前移植进度（决定“能复现到哪一步”）

公开版 patch **只包含已经移植并编译验证过的部分**：

- NT36536e 面板驱动 + KTZ8869 双背光驱动及其 binding；
- Y900 设备树、regulator、`devices/y900` 配置；
- 坐实后的 `/chosen/fdt-handoff`，以及 handoff 验证脚本/结果；
- boot.img 打包与 DTB 注入脚本。

因此他人可以复现：

1. 应用 patch → 配置 → 编译内核/DTB；
2. 用自己设备的 stock.dtb 跑 `devices/handoff/test`；
3. 用自己设备的 stock boot.img 打包 boot.img。

**触控 / 手写笔 / Wi-Fi / 蓝牙 / 音频 / 充电 / 摄像头尚未移植**，所以公开版里没有这些驱动代码——
不是遗漏，而是当前工程还没做到那一步（见 `HARDWARE_MATRIX.md`）。

## 2. 公开版里有哪些硬件参考信息

- `handoff-data/core/stock.dtb`：bootloader 传给内核的完整原始设备树，已确认不含设备序列号/MAC/SSID。
  里面有 Wi-Fi（`cnss_wlan*` / `wcn`）、蓝牙 glink 通道、音频 `lpass`、触控复位/中断 pinctrl 等节点，
  可作为后续 bring-up 的节点与属性参考。
- `handoff-data/core/iomem.txt`、`byname.txt`、`cmdline.txt`：内存布局、分区节点、内核命令行，均不含个人标识。
- `HARDWARE_MATRIX.md`：功能状态矩阵。

## 3. 为什么固件/校准数据不随公开版分发

`y900-survey/fw/` 下的 acdbdata、camera、wifi、firmware 是 **per-device 私有且受厂商版权约束** 的二进制：
可能含板级校准、射频参数、设备私钥相关数据。交接包的 `SAFETY.md` 明确禁止公开分发。

因此公开版只提供**提取方法**，不提供数据本身。每位复现者应从**自己设备**只读提取：

```bash
adb shell 'su -c "ls /vendor/firmware /vendor/etc/acdbdata /vendor/etc/wifi /vendor/etc/camera"'
adb exec-out su -c 'dd if=/dev/block/by-name/<自己的分区> bs=4096' > <file>.img
```

Wi-Fi MAC / 序列号 / SSID 等信息不要写进公开仓库或 issue。

## 4. 非敏感的硬件识别信息（供后续 bring-up）

| 子系统 | 只读盘点结果 | 备注 |
|---|---|---|
| 显示 | `card0-DSI-1`，8 个 SDE CRTC | 面板驱动已在 patch 中 |
| 触控 | `NVTCapacitiveTouchScreen`，10 点，坐标上限 25600×38400 | 驱动未移植 |
| 手写笔 | `NVTCapacitivePen`、`Lenovo Tab Pen Pro 2 Consumer Control/Mouse` | 驱动未移植 |
| 音频 | `sun-qrd-sku2-snd-card` Button/Headset Jack | 驱动未移植 |
| Wi-Fi | 11ax / Wi-Fi 6，频段 5 GHz（具体 SSID/MAC 已脱敏） | `ath12k/cnss` 路径待 bring-up |
| 蓝牙 | Qualcomm `libbluetooth_qti.so`，glink `bt_cp_ctrl` 通道 | 地址已脱敏 |
| 电源 | battery + USB PD + 无线充电 tx 节点，只读盘点正常 | 充电驱动未移植 |

以上内容均不含序列号、MAC、SSID、IP 或个人账号信息。
