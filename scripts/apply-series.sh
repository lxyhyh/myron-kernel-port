#!/usr/bin/env bash
# 对着主线树检查/应用所有补丁（series 顺序）。
# 用法: bash scripts/apply-series.sh [--check|--apply] [--base v7.3]
source "$(dirname "$0")/lib.sh"

MODE="--check"; BASE_IN="$BASE_VER"; TREE_OVERRIDE=""
for a in "$@"; do
  case "$a" in
    --check|--apply) MODE="$a" ;;
    --base) BASE_NEXT=1 ;;
    --tree) TREE_NEXT=1 ;;
    *)
      if [ "${BASE_NEXT:-0}" = 1 ]; then BASE_IN="$a"; BASE_NEXT=0;
      elif [ "${TREE_NEXT:-0}" = 1 ]; then TREE_OVERRIDE="$a"; TREE_NEXT=0; fi ;;
  esac
done

VER="${BASE_IN#v}"
if [ -n "$TREE_OVERRIDE" ]; then TREE="$TREE_OVERRIDE"; else TREE="$ROOT/trees/linux-$VER"; fi
[ -f "$TREE/Makefile" ] || die "找不到内核树 $TREE"
need git

total=0; ok=0; bad=0
for dir in "$ROOT"/patches/*/; do
  [ -f "$dir/series" ] || continue
  log "== $(basename "$dir")"
  while read -r name; do
    file="$dir$name"
    total=$((total + 1))
    if [ ! -f "$file" ]; then
      log "  缺失: $file"; bad=$((bad + 1)); continue
    fi
    # 幂等：缓存恢复的树可能已经打过这个补丁
    if git -C "$TREE" apply --reverse --check "$file" 2>/dev/null; then
      log "  已应用（跳过）: $name"
      ok=$((ok + 1))
      continue
    fi

    if git -C "$TREE" apply --check "$file" 2>/tmp/apply.err; then
      if [ "$MODE" = "--apply" ]; then
        git -C "$TREE" apply "$file" && log "  应用: $name" || { log "  应用失败: $name"; bad=$((bad + 1)); continue; }
      else
        log "  可应用: $name"
      fi
      ok=$((ok + 1))
    else
      log "  冲突: $name"; sed 's/^/    /' /tmp/apply.err | head -5
      bad=$((bad + 1))
    fi
  done < <(series_patches "$dir")
done

log "补丁 $ok/$total 可用，$bad 个失败"
[ "$bad" = 0 ]
