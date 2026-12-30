#!/usr/bin/env bash
# 拉取该机型实际使用的 kernel_platform 三件套（第三方公开源码），用于对照与回退。
# 用法: bash scripts/fetch-platform.sh [--common|--vendor|--all]
source "$(dirname "$0")/lib.sh"

WHAT="${1:---all}"
DEST="$ROOT/trees/platform"
mkdir -p "$DEST"

clone_one() {
  local name="$1" repo="$2" branch="$3" dir="$DEST/$4"
  if [ -d "$dir/.git" ]; then log "跳过（已存在）: $dir"; return 0; fi
  log "克隆 $repo ($branch) -> $dir"
  for i in 1 2 3; do
    rm -rf "$dir"
    git clone --depth 1 --branch "$branch" --single-branch "https://github.com/$repo.git" "$dir" && return 0
    log "第 $i 次失败，重试"; sleep 15
  done
  die "克隆失败: $repo"
}

if [ "$WHAT" = "--all" ] || [ "$WHAT" = "--common" ]; then
  clone_one common P8FU-Development/kernel_platform_kernel-6.12_common myron-ksu-next common
fi
if [ "$WHAT" = "--all" ] || [ "$WHAT" = "--vendor" ]; then
  clone_one vendor lolipuru/android_kernel_xiaomi_sm8850 lineage-24.2 sm8850
  clone_one modules P8FU-Development/android_kernel_xiaomi_sm8850-modules lineage-24.0 sm8850-modules
  clone_one devicetrees P8FU-Development/android_kernel_xiaomi_sm8850-devicetrees lineage-24.0 sm8850-devicetrees
fi

log "完成。目录: $DEST"
