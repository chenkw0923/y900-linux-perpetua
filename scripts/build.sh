#!/bin/bash
# SPDX-License-Identifier: GPL-2.0
# 完整编译 Y900 内核：config + Image + modules + dtbs。
# 用法：./build.sh /path/to/linux-perpetua [OBJDIR]
set -euo pipefail

SRC=${1:?用法: build.sh /path/to/linux-perpetua [OBJDIR]}
OBJ=${2:-../build-y900}

cd "$SRC"

# 工具检查
for t in clang ld.lld flex bison bc; do
    command -v "$t" >/dev/null || { echo "缺少工具: $t" >&2; exit 1; }
done
echo "工具链检查通过: $(clang --version | head -1)"

# 配置
echo "=== 生成配置 ==="
ARCH=arm64 LLVM=1 devices/config y900 "$OBJ"

# 验证关键选项
CFG="$OBJ/.config"
for opt in CONFIG_BUILTIN_DTB_NAME=\"qcom/sm8750-lenovo-y900\" \
           CONFIG_DRM_PANEL_NOVATEK_NT36536=y \
           CONFIG_BACKLIGHT_KTZ8866=y; do
    grep -qF "$opt" "$CFG" || { echo "配置缺失: $opt" >&2; exit 1; }
done
echo "✅ 关键配置选项已生效"

# 编译
echo "=== 编译 Image + modules（约 19 分钟）==="
ARCH=arm64 LLVM=1 make O="$OBJ" -j"$(nproc)" Image modules

# 验证产物
IMG="$OBJ/arch/arm64/boot/Image"
[ -f "$IMG" ] || { echo "Image 未生成" >&2; exit 1; }
echo "✅ Image: $(du -h "$IMG" | cut -f1)"
echo "✅ 模块: $(find "$OBJ" -name '*.ko' | wc -l) 个"

# 确认内置 DTB
strings "$IMG" | grep -qm1 "Lenovo Y900" && echo "✅ 内置 DTB 已在 Image 中" \
    || echo "⚠️ 未找到内置 DTB 字符串，请检查 CONFIG_BUILTIN_DTB_NAME"

echo ""
echo "编译完成。下一步: 坐实 handoff（见 SOP.md 阶段 B）"
