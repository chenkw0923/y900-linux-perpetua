# SAFETY — 安全红线（刷机前必读）

以下规则来自 `linux-perpetua` 的 `add-device` skill，违反任何一条都可能导致变砖。

## 绝对禁止

1. **不要回锁 bootloader**（`fastboot oem lock`）—— ocdt/校验问题会让你彻底开不了机。
2. **不要写这些分区**：vbmeta、dtbo、vendor_boot、bootloader、firmware、modem、
   persist、frp、任何标定分区。Perpetua 只写 `boot` 和（必要时）`init_boot`。
3. **不要改 active slot**（`fastboot set_active`）—— 保持当前槽位，A/B 槽的救命槽
   必须保持 stock 不动。
4. **不要刷网上的/别人的 ocdt、persist、calibration** —— 这些是 per-device 私有数据。

## 刷机前必须确认（Step 0 survey）

- [ ] 能进 bootloader/fastboot（按键组合或命令），且已解锁
- [ ] 哪个槽保持 stock 不动作为救命槽
- [ ] 原厂 `boot.img` / `init_boot.img` 已备份，且读回 SHA-256 校验一致
- [ ] 每一笔分区写入前，都在记录里写明：分区、镜像、槽位、为什么写、怎么恢复

## 写入纪律

- 一次只写一个分区，写完确认能恢复再写下一个。
- ramdisk 也变时：先写 init_boot 并用 stock 内核启动验证，再写 boot。
- 只写 boot = 只替换内核，最安全；bootloader 不动，写回 stock boot.img 就能恢复。
- 充电：reference 内核保持可启动状态直到新内核能正常充电；每次测试前保证电量够
  一次测试 + 恢复，没电就回 reference 内核充。

## 数据边界

- 真机提取的固件/blob/校准（acdbdata、camera、wifi、firmware）是 per-device 私有数据，
  只在本地分析，不要公开分发（含 MAC/序列号）。
- 当前编译的 Image 在 handoff 未验证前**禁止刷主力机**。

## 一条判断原则

> 官方原话：没有 recovery path 就 stop。
> 任何一步不确定能不能恢复，就停下来，不要赌。
