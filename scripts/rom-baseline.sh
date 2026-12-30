#!/usr/bin/env bash
# ROM 基线取证：读 OTA 元数据、解 payload、导出 boot/vendor_dlkm 并统计模块。
# 用法: bash scripts/rom-baseline.sh <ota.zip> [输出目录]
source "$(dirname "$0")/lib.sh"

ZIP="${1:?用法: rom-baseline.sh <ota.zip> [outdir]}"
OUT="${2:-$ROOT/out/rom-baseline}"
mkdir -p "$OUT"
[ -f "$ZIP" ] || die "找不到 $ZIP"

echo '== OTA 元数据'
unzip -p "$ZIP" META-INF/com/android/metadata | tr '\0' '\n' | grep -E 'post-build|post-sdk|post-security' || true

if ! command -v payload-dumper-go >/dev/null 2>&1 && [ ! -x "$ROOT/out/payload/payload-dumper-go" ]; then
  log '需要 payload-dumper-go（ssut/payload-dumper-go 的 linux_arm64 包），放到 out/payload/ 或 PATH'
  exit 1
fi
DUMPER="$(command -v payload-dumper-go || echo "$ROOT/out/payload/payload-dumper-go")"

if [ ! -f "$OUT/payload.bin" ]; then
  log '解出 payload.bin（几个 G，耐心）'
  unzip -p "$ZIP" payload.bin > "$OUT/payload.bin"
fi
log '导出分区 boot/vendor_boot/vendor_dlkm/dtbo'
"$DUMPER" -p boot,vendor_boot,vendor_dlkm,dtbo -o "$OUT" "$OUT/payload.bin" >/dev/null

echo '== 内核版本'
strings -n 8 "$OUT/boot.img" | grep -m1 'Linux version' || true
echo '== vendor_dlkm 模块数（modules.dep 行数）'
debugfs -R 'cat /lib/modules/modules.dep' "$OUT/vendor_dlkm.img" 2>/dev/null | wc -l
echo "输出目录: $OUT"
