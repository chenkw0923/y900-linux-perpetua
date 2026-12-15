# boot.img 本地打包报告 — 2026-12-15 23:32 GMT+8

> 本步骤**完全在本机完成**，没有对平板执行任何写入、重启、刷机或槽位操作。

## 输入

| 文件 | 用途 | SHA-256 |
|---|---|---|
| `stock-images/boot_a.img` | 模板（保留 header、分区大小、AVB salt/属性） | `f403269a76a2c8175043622145005ebb378ea84e777030bcc1e7f65f862f30a7` |
| `Image-y900-7.3.7.handoff` | 新内核载荷（已注入验证通过的 handoff DTB） | `27771906afd930631d313614505e6c5f14bef6634ba042bb0b329225993d8a04` |

## 工具

- Perpetua 上游 `devices/boot/android-gki`（从源码 raw 获取，原样使用）。
- `avbtool` 1.3.0（AOSP LineageOS 镜像获取；仅用于读取 stock AVB 信息并写入 unsigned hash footer）。
- 打包命令：
  ```
  python3 android-gki boot stock-images/boot_a.img \
      Image-y900-7.3.7.handoff boot-y900-7.3.7.handoff.img
  ```

## 产物

- 文件：`boot-y900-7.3.7.handoff.img`
- 大小：100,663,296 B（与 stock boot 分区等长）
- SHA-256：`91150cf51a52b8a6b4ff112a63ee030d1a6c5e43e651659d5ec206c8ad1cb39d`

## 校验

- `avbtool info_image`：footer version 1.0，原图大小 42,803,200 B，盐值沿用 stock
  `2238e47a...9ffdf7`，算法 `NONE`（unsigned hash footer），属性沿用 stock。
- 手工复算：`sha256(salt + image[0:42803200])`
  = `613664b6acc1a5015d0b4aea993869f98adda0ac8e87a6e921b583e3b42c739c`，
  与 AVB hash descriptor 中的 digest 完全一致。
- Boot header：`ANDROID!`，header version 4，kernel_size = 42,797,568 B；
  内核载荷位于 4096 字节页边界处，逐字节等于 `Image-y900-7.3.7.handoff`。

## 安全边界

- 本镜像**仅在本机生成**，未推送、未刷入、未写任何分区。
- 恢复路径：需要回退时，把 `stock-images/boot_a.img` 写回 `boot_a` 即可
  （当前活动槽 `_a`；`boot_b` / `init_boot_*` 均保持 stock 并有备份）。
- **在用户完成数据备份并明确授权前，不执行任何刷机动作。**
