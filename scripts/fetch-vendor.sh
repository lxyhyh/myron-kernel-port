#!/usr/bin/env bash
# 拉取小米 myron-w-oss 厂商 overlay（浅克隆，约 35MB）。
source "$(dirname "$0")/lib.sh"

DST="$VENDOR"
if [ -d "$DST/.git" ]; then
  log "已存在: $DST（$(git -C "$DST" rev-parse --short HEAD)）"
  exit 0
fi

mkdir -p "$ROOT/trees"
need git
log "克隆 MiCode/Xiaomi_Kernel_OpenSource ($VENDOR_BRANCH)"
for i in 1 2 3; do
  rm -rf "$DST"
  if git clone --depth 1 --branch "$VENDOR_BRANCH" --single-branch \
      https://github.com/MiCode/Xiaomi_Kernel_OpenSource.git "$DST"; then
    break
  fi
  log "第 $i 次失败，重试"
  sleep 10
done
[ -d "$DST/.git" ] || die "克隆失败"

log "提交: $(git -C "$DST" log -1 --format='%H %s')"
log "文件数: $(git -C "$DST" ls-files | wc -l)"
