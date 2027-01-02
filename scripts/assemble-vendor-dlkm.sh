#!/usr/bin/env bash
# 汇总 .ko → depmod → vendor_dlkm.img
# 用法: assemble-vendor-dlkm.sh <modules_dir(含*.ko)> <Image> <out_dir>
set -euo pipefail
SRC="${1:?modules dir}"
IMAGE="${2:?Image}"
OUT="${3:?out dir}"
VER=$(strings "$IMAGE" | grep -m1 'Linux version' | awk '{print $3}' | sed 's/#.*//')
[ -n "$VER" ] || { echo '无法从 Image 取版本'; exit 1; }
echo "kernel release: $VER"
ROOT="$OUT/root"
MODDIR="$ROOT/lib/modules/$VER"
rm -rf "$ROOT"; mkdir -p "$MODDIR"
n=0
while IFS= read -r ko; do cp "$ko" "$MODDIR/"; n=$((n+1)); done < <(find "$SRC" -name '*.ko' -type f)
echo "modules: $n"
[ "$n" -gt 0 ] || { echo '没有 .ko，跳过'; exit 0; }
if command -v depmod >/dev/null 2>&1; then depmod -b "$ROOT" "$VER"; else echo "WARN: 无 depmod，生成最小 modules.dep"; for f in "$MODDIR"/*.ko; do echo "$(basename $f):"; done > "$MODDIR/modules.dep"; fi
ls "$MODDIR" | grep '\.ko$' | sed 's/^/kernel\//' > "$MODDIR/modules.load"
mkfs.ext4 -q -L vendor_dlkm -d "$ROOT/lib" -t ext4 "$OUT/vendor_dlkm.img" 256M 2>/dev/null || mke2fs -q -t ext4 -L vendor_dlkm -d "$ROOT/lib" "$OUT/vendor_dlkm.img" 256M
ls -l "$OUT/vendor_dlkm.img"
echo "modules.dep 行数: $(wc -l < "$MODDIR/modules.dep")"