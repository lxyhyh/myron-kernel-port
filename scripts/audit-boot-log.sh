#!/usr/bin/env bash
# 审计 QEMU 串口日志：只认明确成功信号；panic/BUG 失败，WARNING 记录但不阻塞。
# 用法: bash scripts/audit-boot-log.sh <log> <期望版本前缀，如 'Linux version 7.3'> [标记]
set -uo pipefail

LOG="${1:?用法: audit-boot-log.sh <log> <版本前缀> [标记]}"
EXPECT_VER="${2:?缺少期望版本前缀}"
MARK="${3:-BOOT_TEST_OK}"

fail=0
check() { if grep -qE "$2" "$LOG"; then echo "OK: $1"; else echo "FAIL: $1"; fail=1; fi; }
deny()  { if grep -qE "$2" "$LOG"; then echo "FAIL: $1"; grep -m3 -E "$2" "$LOG" | sed 's/^/    /'; fail=1; else echo "OK: 无 $1"; fi; }

echo "== 审计 $LOG"
check "启动标记 $MARK" "$MARK"
check "内核版本 $EXPECT_VER" "$EXPECT_VER"
check "已进入 userspace" "Run /init as init process|init reached userspace"
deny  "Kernel panic" "Kernel panic"
deny  "Kernel BUG" "kernel BUG at|BUG: kernel"
deny  "Oops" "Oops:|Internal error|Synchronous External Abort"

warn=$(grep -cE 'WARNING:' "$LOG" 2>/dev/null || true)
if [ "${warn:-0}" -gt 0 ] 2>/dev/null; then
  echo "注意: 日志里有 $warn 条 WARNING（不判失败，仅记录）"
  grep -m2 'WARNING:' "$LOG" | sed 's/^/    /'
fi

if [ "$fail" = 0 ]; then echo "结果: PASS"; else echo "结果: FAIL"; fi
exit "$fail"
