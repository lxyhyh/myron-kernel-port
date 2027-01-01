#!/usr/bin/env bash
# 用 CI 编出的 Image + initramfs 生成可刷 boot.img（header v4，base 0x10000000）
# 用法: bash scripts/make-boot-image.sh <4k|16k> <out.img>
set -euo pipefail
PAGES="${1:?page size 4k|16k}"
OUT="${2:?output path}"
TREE="trees/ack-7.3"
IMAGE="$TREE/arch/arm64/boot/Image"
RAMDISK="out/initramfs-$PAGES/initramfs.cpio.gz"
CMDLINE="console=ttyMSM0,115200n8 androidboot.hardware=qcom androidboot.console=ttyMSM0"
python3 -m pip install --quiet --disable-pip-version-check mkbootimg 2>/dev/null || pip3 install --quiet mkbootimg
python3 - "$IMAGE" "$RAMDISK" "$OUT" <<'PY'
import sys, mkbootimg
image, ramdisk, out = sys.argv[1], sys.argv[2], sys.argv[3]
mkbootimg.mkbootimg(
    kernel=open(image,'rb').read(),
    ramdisk=open(ramdisk,'rb').read(),
    cmdline='console=ttyMSM0,115200n8 androidboot.hardware=qcom androidboot.console=ttyMSM0',
    base=0x10000000,
    pagesize=4096,
    header_version=4,
    output=out,
)
print('wrote', out)
PY
ls -l "$OUT"
sha256sum "$OUT"