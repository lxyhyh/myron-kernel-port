#!/usr/bin/env bash
# 把 Linux stable（linux-7.3.y）合并进当前 ACK 树，模拟 P8FU 合并 6.12.123 的做法。
# 用法: bash scripts/merge-stable.sh [v7.3.11] [--check]
#   --check  只尝试合并并报告冲突，结束后 abort，不改工作区
source "$(dirname "$0")/lib.sh"

TAG="${1:-v7.3.11}"; MODE="merge"
[ "${2:-}" = "--check" ] && MODE="check"
TREE="$ROOT/trees/ack-7.3"
[ -d "$TREE/.git" ] || die "先跑 scripts/fetch-ack.sh"
need git

log "拉取 stable 标签 $TAG（depth 1）"
git -C "$TREE" fetch --depth 1 https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git "refs/tags/$TAG" || die "拉取失败"

log "尝试合并 $TAG"
if git -C "$TREE" merge --no-ff --no-commit FETCH_HEAD; then
  if [ "$MODE" = "check" ]; then
    log "无冲突（check 模式，撤销合并）"; git -C "$TREE" merge --abort
  else
    git -C "$TREE" commit -m "Merge Linux $TAG into ACK android18-7.3-lts"; log "合并完成"
  fi
else
  log "有冲突，文件列表："
  git -C "$TREE" diff --name-only --diff-filter=U | sed 's/^/  /' | head -50
  git -C "$TREE" merge --abort 2>/dev/null || true
  die "需要人工解决冲突后再合并（脚本已 abort，工作区干净）"
fi

log "当前版本: $(sed -n '1,4p' "$TREE/Makefile" | tr '\n' ' ')"
