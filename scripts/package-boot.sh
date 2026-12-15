#!/bin/bash
# SPDX-License-Identifier: GPL-2.0
# 用真机 stock boot.img 打包可刷的 boot.img（保留 header/AVB）。
# 用法：./package-boot.sh <stock-boot.img> <Image> <output-boot.img> [perpetua源码路径]
set -euo pipefail

STOCK=${1:?用法: package-boot.sh <stock-boot.img> <Image> <output> [源码路径]}
IMAGE=${2:?缺少 Image 路径}
OUT=${3:?缺少输出路径}
SRC=${4:-.}

[ -f "$STOCK" ] || { echo "stock boot.img 不存在: $STOCK" >&2; exit 1; }
[ -f "$IMAGE" ] || { echo "Image 不存在: $IMAGE" >&2; exit 1; }

# 工具检查
for t in avbtool unpack_bootimg; do
    command -v "$t" >/dev/null || echo "⚠️ 缺少 $t，android-gki 需要它" >&2
done

ADAPTER="$SRC/devices/boot/android-gki"
[ -x "$ADAPTER" ] || { echo "找不到 devices/boot/android-gki" >&2; exit 1; }

echo "=== 分析 stock boot.img ==="
unpack_bootimg --boot_img "$STOCK" 2>/dev/null | head -20 || true

echo ""
echo "=== 打包 ==="
"$ADAPTER" boot "$STOCK" "$IMAGE" "$OUT"

echo ""
echo "=== 产物 ==="
[ -f "$OUT" ] || { echo "打包失败，未生成 $OUT" >&2; exit 1; }
ls -lh "$OUT"
sha256sum "$OUT"

echo ""
echo "⚠️ 刷机前确认 SAFETY.md 红线；只写 boot/init_boot，不改槽位，不回锁"
