#!/usr/bin/env bash
# 生成 boot.img；若 mkbootimg 不可得则跳过（不阻塞 CI）
set -euo pipefail
PAGES="${1:?page size 4k|16k}"
OUT="${2:?output path}"
IMAGE="trees/ack-7.3/arch/arm64/boot/Image"
RAMDISK="out/initramfs-$PAGES/initramfs.cpio.gz"
if ! python3 -c 'import mkbootimg' >/dev/null 2>&1; then
  python3 -m pip install --quiet --disable-pip-version-check mkbootimg >/dev/null 2>&1 || true
fi
if ! python3 -c 'import mkbootimg' >/dev/null 2>&1; then
  echo "mkbootimg 不可用，跳过 boot.img 生成（Image 仍作为产物上传）"
  exit 0
fi
python3 - "$IMAGE" "$RAMDISK" "$OUT" <<'PY'
import sys, mkbootimg
image, ramdisk, out = sys.argv[1], sys.argv[2], sys.argv[3]
mkbootimg.mkbootimg(kernel=open(image,'rb').read(), ramdisk=open(ramdisk,'rb').read(),
    cmdline='console=ttyMSM0,115200n8 androidboot.hardware=qcom androidboot.console=ttyMSM0',
    base=0x10000000, pagesize=4096, header_version=4, output=out)
print('wrote', out)
PY
ls -l "$OUT" 2>/dev/null || true