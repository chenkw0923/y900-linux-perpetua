#!/bin/bash
# SPDX-License-Identifier: GPL-2.0
# 在 Perpetua 源码树上应用 Y900 移植 patch。
# 用法：./apply-port.sh /path/to/linux-perpetua
set -euo pipefail

SRC=${1:?用法: apply-port.sh /path/to/linux-perpetua}
PORT_DIR=$(cd "$(dirname "$0")/.." && pwd)

cd "$SRC"
# 确认是目标版本
if ! grep -q 'PATCHLEVEL = 3' Makefile || ! grep -q 'SUBLEVEL = 7' Makefile; then
    echo "警告: 该源码可能不是 Linux 7.3.7，patch 可能无法干净应用" >&2
fi

# 确认还没应用过
if [ -f devices/y900/device ]; then
    echo "错误: devices/y900 已存在，patch 可能已应用" >&2
    exit 1
fi

git checkout -b y900-port 2>/dev/null || echo "分支 y900-port 已存在，继续"
git apply "$PORT_DIR/y900-port.patch"
echo "✅ patch 应用成功"
git status --short
echo ""
echo "下一步: ./scripts/build.sh $SRC"
