#!/usr/bin/env bash
# 厂商驱动移植探针：把 qcom/opensource/<module> 拷到 ACK 树外挂目录，
# 用 ACK 作为 KERNEL_SRC 尝试 out-of-tree 编译，输出报错用于逐个修 API。
# 用法: bash scripts/vendor-probe.sh <module> [额外 CONFIG_X=m ...]
source "$(dirname "$0")/lib.sh"

MOD="${1:?用法: vendor-probe.sh <module> [CONFIG_X=m ...]}"; shift || true
SRC="$ROOT/trees/sm8850-modules/qcom/opensource/$MOD"
ACK="$ROOT/trees/ack-7.3"
[ -d "$SRC" ] || die "找不到厂商源码: $SRC（先跑 scripts/fetch-platform.sh）"
[ -d "$ACK/.git" ] || die "先跑 scripts/fetch-ack.sh"

DST="$ACK/vendor/qcom/$MOD"
rm -rf "$DST"
mkdir -p "$(dirname "$DST")"
cp -a "$SRC" "$DST"
log "源码已拷到 $DST"

CFGS=""
for c in "$@"; do CFGS="$CFGS $c"; done

LOG="$ROOT/out/vendor-probe-$MOD.log"
mkdir -p "$ROOT/out"
log "用 ACK 编 $MOD（日志 $LOG）"
( cd "$DST" && \
  make -C "$DST" KERNEL_SRC="$ACK" M="$DST" ARCH=arm64 LLVM=1 CC="clang" \
       KBUILD_OPTIONS="$CFGS" \
       modules ) 2>&1 | tee "$LOG" | tail -60

if grep -qE '^  (CC|LD) \[M\]' "$LOG" && ! grep -qE 'Error [0-9]|error:' "$LOG"; then
  log "结果: 编译通过（$MOD）"
else
  log "结果: 有错误，末尾日志："
  tail -20 "$LOG"
fi
