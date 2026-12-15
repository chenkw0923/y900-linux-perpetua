# HARDWARE MATRIX — 硬件支持现状

来源：`arkylin/y900-linux@y900/diag-7.3` reference 内核的设备树与提交。
这是移植后短期内能期望的基线。

## 已验证可用 ✅（reference 内核）

| 功能 | 实现 | 移植状态 |
|---|---|---|
| 显示 3840×2560 双 DSI | NT36536e 面板 + KTZ8869 双背光 + DSC | ✅ 驱动已移植 |
| UFS 存储 | MCQ / ESI / UFS reset | ✅ 设备树已接 |
| USB 外设模式 | peripheral / high-speed | ✅ 设备树已接 |
| ramoops/pstore | 崩溃日志 | ✅ 已开启 |

## 未 bring-up ❌（需逐项攻）

| 功能 | 缺什么 | 难度 | 依赖的真机数据 |
|---|---|---|---|
| 触控 | 设备树里无 touchscreen 节点，缺驱动 | 中 | `fw/_vendor_firmware` 里的触控固件；hw_nodes |
| 手写笔 | 无 stylus 节点，压感/充电驱动缺失 | 高 | 触控固件 + HID 节点 + 笔固件 |
| Wi-Fi | 无 ath12k 节点，缺板地址 | 中 | `fw/_vendor_etc_wifi` + 板地址（cmdline/fdt） |
| 蓝牙 | 无串口/固件节点 | 中 | `fw/_vendor_firmware` 里的 .btfw/.clnw + 地址 |
| 音频 | remoteproc_adsp/cdsp 仍 disabled，缺 ACDB/UCM | 高 | `fw/_vendor_etc_acdbdata`（432MB）|
| 充电/电池 | 无 fuel gauge / charger 节点 | 高（没电无法测试）| reference 内核的对应驱动参考 |
| 摄像头 | 无 CAMSS/传感器节点 | 高 | `fw/_vendor_etc_camera` + sensor 驱动 |
| 休眠唤醒 | 未配 s2idle/suspend | 中 | 真机验证 |
| 基带/电话短信 | remoteproc_mpss disabled | 极高 |  modem 固件 + dmail 端点（私有）|

## 关键判断

- **第一轮目标**：显示 + 存储 + 能进 userspace + 能充电。这决定内核能不能"活着"。
- **充电优先级最高**：在它工作前，每次测试都在耗电，必须频繁回 reference 内核充电。
- **笔和相机是最难的**：涉及私有固件 + 硬件控制环，属于长期项目，不要指望短期内完成。
- **电话短信不在主线目标里**：SM8750 平板版可能根本无基带（WiFi 版），需先确认硬件。

## 每项的 bring-up 三步法（官方 add-device skill）

1. **Import**：只导入本树缺的（设备树节点 + 本树没有的驱动），从 reference 取（当参考，不当 base）。
2. **Boot as is**：原样启动，不许改，看什么坏。
3. **Fix**：只修第 2 步证明坏掉的，一次一个；优先上游 commit，其次重写 reference 的 fix。

禁止引入：board check（`of_machine_is_compatible` 在驱动里）、文本包含代码、
module 参数开关硬件、vendor stack（vendor charger/sensor/touch 框架）、out-of-tree 模块。
`devices/check` 会强制检查这些。
