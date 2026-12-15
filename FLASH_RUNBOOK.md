# Y900 boot.img 刷测与回退手册

> 状态：**待用户完成数据备份并明确授权后才可执行**。
> 本文件只是预案；在授权前，不得执行其中任何 `fastboot flash` / `adb reboot bootloader` 命令。

## 0. 前置条件（必须全部满足）

- [ ] 用户已完成平板用户数据备份，并明确说“可以刷”。
- [ ] 设备电量充足（当前只读盘点为 73% 且正在充电；刷测前建议 ≥50%）。
- [ ] 当前活动槽为 `_a`（已确认）。
- [ ] 四份 stock 镜像已备份且校验一致：
  - `stock-images/boot_a.img`  `f403269a...f30a7`
  - `stock-images/init_boot_a.img` `18bd228c...af23`
  - `stock-images/boot_b.img` `c9781e87...5bc`
  - `stock-images/init_boot_b.img` `0f56af42...24b1`
  详见 `stock-images/SHA256SUMS.txt`。
- [ ] 待刷镜像已就绪：
  - `boot-y900-7.3.7.handoff.img`
  - SHA-256 `91150cf51a52b8a6b4ff112a63ee030d1a6c5e43e651659d5ec206c8ad1cb39d`
- [ ] bootloader 已解锁（需在授权后进入 fastboot 用 `fastboot getvar unlocked` 确认）。

## 1. 用户数据备份建议（由用户执行）

- 照片/视频/文档/下载目录复制到电脑并抽查可打开；
- 微信/QQ 等用应用内“聊天记录备份与迁移”；
- 联系人、短信、日历导出或云同步；
- 验证码生成器、账号二次验证、游戏账号绑定状态单独确认；
- 备份完成后告诉助手“备份已完成，可以刷机”。

## 2. 刷机（仅在授权后）

```bash
cd y900-perpetua-port

# 2.1 只读确认当前状态（进 bootloader 后）
adb devices
adb shell getprop ro.boot.slot_suffix          # 应为 _a
adb reboot bootloader                          # ⚠️ 设备状态变化，需授权
fastboot devices
fastboot getvar unlocked                       # 必须 yes；否则停止
fastboot getvar current-slot                   # 必须 _a；否则停止

# 2.2 只写 boot 分区（本次 ramdisk 未变，不需要写 init_boot）
fastboot flash boot boot-y900-7.3.7.handoff.img

# 2.3 启动
fastboot reboot
```

**绝对不要执行**：
`fastboot oem lock`、`fastboot set_active`、
`fastboot flash vbmeta|dtbo|vendor_boot|bootloader|firmware|modem|persist|frp|init_boot`（本次）。

## 3. 启动后验证

```bash
adb shell uname -r
# 期望：7.3.7-perpetua（或含 perpetua 的 7.3.7 版本串）

adb shell 'cat /sys/firmware/devicetree/base/chosen/linux,fdt-handoff; echo'
# 期望：属性存在且为空 → 证明内置树被采用

adb shell 'dmesg | grep -i -E "fdt|handoff|y900|NT36536|ktz8869|sm8750" | head -80'
adb shell 'dmesg | grep -i -E "error|fail|panic" | tail -50'
```

若 ADB 起不来，先不要反复刷；按 `SAFETY.md` 走 recovery 路径，离线分析 pstore / earlycon。

## 4. 回退（任何异常都先回 stock）

```bash
adb reboot bootloader                          # ⚠️ 需授权
fastboot flash boot stock-images/boot_a.img
fastboot reboot
```

回退后验证：系统正常进 Android，`uname -r` 恢复 stock 版本，触控/Wi-Fi/充电正常。
`boot_b` / `init_boot_b` 始终保持 stock，作为救命槽不动。

## 5. 写入记录（每次刷前填）

| 时间 | 分区 | 镜像 | 槽位 | 为什么写 | 回退方法 |
|---|---|---|---|---|---|
| 待填 | boot | `boot-y900-7.3.7.handoff.img` | _a | 测试 Perpetua 7.3.7 内核 | 写回 `stock-images/boot_a.img` |
