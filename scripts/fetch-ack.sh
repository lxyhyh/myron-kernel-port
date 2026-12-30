#!/usr/bin/env bash
# 拉取 Android Common Kernel 7.3 基线（真 Android 平台层，不是 torvalds 裸主线）。
# 分支来自 configs/ack-branch（默认 android18-7.3-lts）。
source "$(dirname "$0")/lib.sh"

BRANCH="$(cat "$ROOT/configs/ack-branch" 2>/dev/null || echo android18-7.3-lts)"
DST="$ROOT/trees/ack-7.3"
[ -d "$DST/.git" ] && { log "已存在: $DST（$(git -C "$DST" rev-parse --short HEAD)）"; exit 0; }

mkdir -p "$ROOT/trees"
need git
log "克隆 aosp-mirror-neo/kernel_common ($BRANCH) -> $DST（约 1.5~2G，耐心等）"
for i in 1 2 3 4 5; do
  rm -rf "$DST"
  if git clone --depth 1 --branch "$BRANCH" --single-branch \
      https://github.com/aosp-mirror-neo/kernel_common.git "$DST"; then
    break
  fi
  log "第 $i 次失败，重试"; sleep 20
done
[ -d "$DST/.git" ] || die "克隆失败"
log "基线: $(sed -n '1,4p' "$DST/Makefile" | tr '\n' ' ')"
