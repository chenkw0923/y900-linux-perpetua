#!/bin/bash
# SPDX-License-Identifier: GPL-2.0
# 从 stock.dtb 解析 fdt-handoff 需要的三要素：compatible / model / bootargs token。
# 用法：./parse-stock-dtb.sh /path/to/stock.dtb [linux-perpetua 源码路径]
set -euo pipefail

DTB=${1:?用法: parse-stock-dtb.sh /path/to/stock.dtb [源码路径]}
SRC=${2:-.}
[ -f "$DTB" ] || { echo "文件不存在: $DTB" >&2; exit 1; }

# 找 dtc（优先用 Perpetua 源码里编出来的，其次系统）
if [ -x "$SRC/scripts/dtc/dtc" ]; then
    DTC="$SRC/scripts/dtc/dtc"
elif command -v dtc >/dev/null; then
    DTC=$(command -v dtc)
else
    echo "缺少 dtc。可先在内核树编译: make -C $SRC scripts/dtc/dtc" >&2
    echo "或安装: sudo apt-get install -y device-tree-compiler" >&2
    exit 1
fi

echo "使用 dtc: $DTC"
TMP=$(mktemp)
$DTC -I dtb -O dts -o "$TMP" "$DTB"

echo ""
echo "===== STOCK COMPATIBLE ====="
grep -m1 'compatible =' "$TMP"

echo ""
echo "===== STOCK MODEL ====="
grep -m1 'model =' "$TMP"

echo ""
echo "===== STOCK BOOTARGS ====="
BOOTARGS=$(grep -m1 'bootargs =' "$TMP" || true)
echo "$BOOTARGS"

echo ""
echo "===== /chosen 节点（供参考）====="
grep -n -A20 'chosen' "$TMP" | head -40

echo ""
echo "===== 记忆体节点（核对 iomem）====="
grep -n -A5 'device_type = "memory"' "$TMP" | head -20

echo ""
echo "===== 建议的 handoff 配置 ====="
COMPAT=$(grep -m1 'compatible =' "$TMP" | sed 's/.*compatible = //;s/;//')
MODEL=$(grep -m1 'model =' "$TMP" | sed 's/.*model = //;s/;//')
echo "  stock-compatible = $COMPAT;"
echo "  stock-model = $MODEL;"
echo "  # stock-bootargs: 从上面 bootargs 里挑一个能唯一识别设备的 token"
echo "  # 例如联想起的 bootargs 里可能有 lenovo,xxx 或项目名"
echo ""
echo "⚠️ 这些值填入 DTS 后，必须跑 devices/handoff/test 三组用例验证"
echo "KERNEL_START / KERNEL_END 从 iomem.txt 的 Kernel code/data 行取"

rm -f "$TMP"
