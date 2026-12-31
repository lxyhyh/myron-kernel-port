#!/usr/bin/env bash
# 拉取该机型实际使用的 kernel_platform 源码（社区公开镜像），用于模块移植与对照。
# 用法: bash scripts/fetch-platform.sh [--all|--socrepo|--vendor]
source "$(dirname "$0")/lib.sh"

WHAT="${1:---all}"
DEST="$ROOT/trees"
mkdir -p "$DEST"

clone_one() {
  local repo="$1" branch="$2" dir="$DEST/$3"
  if [ -d "$dir/.git" ]; then log "跳过（已存在）: $dir"; return 0; fi
  log "克隆 $repo ($branch) -> $dir"
  for i in 1 2 3; do
    rm -rf "$dir"
    git clone --depth 1 --branch "$branch" --single-branch "https://github.com/$repo.git" "$dir" && return 0
    log "第 $i 次失败，重试"; sleep 15
  done
  die "克隆失败: $repo"
}

if [ "$WHAT" = "--all" ] || [ "$WHAT" = "--socrepo" ]; then
  # 完整 6.12 内核（ACK 6.12.123 + Qualcomm soc 驱动），社区公开镜像
  clone_one yuwenhua653/android_kernel_xiaomi_sm8850 lineage-24.0 sm8850-socrepo
fi
if [ "$WHAT" = "--all" ] || [ "$WHAT" = "--vendor" ]; then
  clone_one lolipuru/android_kernel_xiaomi_sm8850 lineage-24.2 kernel-sm8850
  clone_one lolipuru/android_kernel_xiaomi_sm8850-modules lineage-24.2 sm8850-modules
  clone_one P8FU-Development/android_kernel_xiaomi_sm8850-devicetrees lineage-24.0 sm8850-devicetrees
fi

log "完成。目录: $DEST"
