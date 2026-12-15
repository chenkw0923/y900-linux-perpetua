# Y900 (TB522FU) linux-perpetua 公开交接包（已脱敏）

本目录由 `scripts/make-public-package.py` 从原始交接包生成。

## 已移除的内容

- 设备序列号、Wi-Fi/蓝牙 MAC、Wi-Fi SSID、IP、BSSID 等日志
  （`getprop.txt`、`bootconfig.txt`、`HARDWARE_READONLY_SURVEY.txt`）
- 厂商 stock 分区镜像与派生 boot.img / Image 二进制
- 厂商固件与校准数据 `fw/`

## 保留的内容

- 交接文档、SOP、安全规则、硬件矩阵
- 移植 patch（含坐实后的 handoff 配置）
- handoff 解析/验证脚本、验证结果、脱敏后的 stock.dtb 与 DTB 变体
- 打包/注入脚本（不含二进制产物）

上传前请再次自行检查：`grep -aRInE '<YOUR_SERIAL>|([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}' .`
