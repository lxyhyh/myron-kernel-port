#!/usr/bin/env bash
# 造一个最小 initramfs：静态 init 只做三件事——打印标记、打印内核版本、关机。
# 用法: bash scripts/build-initramfs.sh <输出目录> [标记文字]
# 需要: aarch64-linux-gnu-gcc（CI 里 apt 装 gcc-aarch64-linux-gnu）
set -euo pipefail

OUT="${1:?用法: build-initramfs.sh <输出目录> [标记]}"
MARK="${2:-BOOT_TEST_OK}"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"   # 转绝对路径：后面会 cd 进临时目录
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

if ! command -v aarch64-linux-gnu-gcc >/dev/null 2>&1; then
  echo "缺少 aarch64-linux-gnu-gcc（Ubuntu: apt-get install -y gcc-aarch64-linux-gnu）" >&2
  exit 1
fi

cat > "$WORK/init.c" <<EOF
#include <unistd.h>
#include <string.h>
#include <sys/reboot.h>
#include <fcntl.h>

static void puts_fd(int fd, const char *s) { write(fd, s, strlen(s)); }

int main(void) {
    int fd = open("/dev/kmsg", O_WRONLY);
    puts_fd(1, "\n$MARK\n");
    if (fd >= 0) puts_fd(fd, "$MARK init reached userspace\n");
    sync();
    reboot(RB_POWER_OFF);
    for (;;) pause();
}
EOF

aarch64-linux-gnu-gcc -static -O2 -o "$WORK/init" "$WORK/init.c"
mkdir -p "$WORK/root"
cp "$WORK/init" "$WORK/root/init"
chmod +x "$WORK/root/init"
mkdir -p "$WORK/root/dev" "$WORK/root/proc" "$WORK/root/sys"
( cd "$WORK/root" && find . -print0 | cpio --null -ov --format=newc 2>/dev/null | gzip -9 > "$OUT/initramfs.cpio.gz" )
ls -l "$OUT/initramfs.cpio.gz"
echo "标记文字: $MARK"
