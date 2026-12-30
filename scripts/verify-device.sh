#!/usr/bin/env bash
# 设备取证：有 adb 时直接读，没有则打印需要执行的命令。
# DSH 手机环境里用 mcp__phone__android_shell 执行同样命令。
set -uo pipefail

OUT="$(cd "$(dirname "$0")/.." && pwd)/evidence"
mkdir -p "$OUT"

CMDS=(
  'cat /proc/cmdline'
  'uname -a'
  'getconf PAGESIZE'
  'zcat /proc/config.gz'
  'ls /vendor/lib/modules'
  'getprop'
)

if ! command -v adb >/dev/null 2>&1; then
  echo "没有 adb。请在 DSH 里用 mcp__phone__android_shell 执行："
  for c in "${CMDS[@]}"; do echo "  $c"; done
  exit 0
fi

adb shell cat /proc/cmdline > "$OUT/device-cmdline.txt"
adb shell uname -a > "$OUT/device-uname.txt"
adb shell getconf PAGESIZE > "$OUT/device-pagesize.txt"
adb shell zcat /proc/config.gz > "$OUT/device-config.gz.config" 2>/dev/null || true
adb shell ls /vendor/lib/modules > "$OUT/device-modules.txt"
adb shell getprop > "$OUT/device-getprop.txt"
echo "已写入 $OUT"
