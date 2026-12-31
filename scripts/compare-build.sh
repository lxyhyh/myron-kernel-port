#!/usr/bin/env bash
# 对照检查 CI 产物：镜像、配置、启动日志。
# 用法: bash scripts/compare-build.sh <artifacts-dir>
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DIR="${1:?用法: compare-build.sh <artifacts-dir>}"
fail=0
say() { printf '%s\n' "$*"; }
chk() { if eval "$2"; then say "OK   $1"; else say "FAIL $1"; fail=1; fi; }

say "== 产物目录 $DIR"
say '--- 镜像'
for img in $(find "$DIR" -name Image -type f); do
  sz=$(stat -c%s "$img")
  say "  $img  ${sz} 字节"
  chk "Image 大于 5MB" "[ $sz -gt 5000000 ]"
done

say '--- 配置'
for cfg in $(find "$DIR" -name '*.resolved.config'); do
  say "  $cfg"
  grep -E 'CONFIG_ARM64_(4K|16K|64K)_PAGES|CONFIG_ARM64_VA_BITS=' "$cfg" | sed 's/^/    /'
  chk "没有把 CONFIG_MODULES 关掉" "grep -q '^CONFIG_MODULES=y' $cfg"
done

say '--- 启动日志'
for log in $(find "$DIR" -name 'boot-*.log'); do
  say "  $log"
  grep -c 'BOOT_TEST_OK' "$log" | sed 's/^/    BOOT_TEST_OK 次数: /'
  chk "有 BOOT_TEST_OK" "grep -q BOOT_TEST_OK $log"
  chk "版本是 7.3" "grep -q 'Linux version 7.3' $log"
  chk "无 Kernel panic" "! grep -q 'Kernel panic' $log"
done

[ $fail -eq 0 ] && say '结论: PASS' || say '结论: 有问题，见上面 FAIL'
exit $fail
