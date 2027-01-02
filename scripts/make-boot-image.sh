#!/usr/bin/env bash
# 用 CI 编出的 Image + initramfs 生成 boot.img（Android boot header v4）
set -euo pipefail
PAGES="${1:?page size 4k|16k}"
OUT="${2:?output path}"
IMAGE="trees/ack-7.3/arch/arm64/boot/Image"
RAMDISK="out/initramfs-$PAGES/initramfs.cpio.gz"
python3 scripts/bootimg.py pack "$IMAGE" "$RAMDISK" "" "$OUT"
python3 scripts/bootimg.py parse "$OUT"
ls -l "$OUT"
sha256sum "$OUT"