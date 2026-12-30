#!/usr/bin/env bash
# 拼出 4K/16K 的 .config（纯文本合并，不编译）。
# 用法: bash scripts/build-config.sh 4k|16k [--ci] [--resolve] [--base v7.3]
source "$(dirname "$0")/lib.sh"

PAGES="${1:-4k}"; shift || true
CI=0; RESOLVE=0; BASE_IN="$BASE_VER"; TREE_OVERRIDE=""; EXTRA_FRAGS=()
for a in "$@"; do
  case "$a" in
    --ci) CI=1 ;;
    --resolve) RESOLVE=1 ;;
    --base) BASE_NEXT=1 ;;
    --tree) TREE_NEXT=1 ;;
    --fragment) FRAG_NEXT=1 ;;
    *)
      if [ "${BASE_NEXT:-0}" = 1 ]; then BASE_IN="$a"; BASE_NEXT=0;
      elif [ "${TREE_NEXT:-0}" = 1 ]; then TREE_OVERRIDE="$a"; TREE_NEXT=0;
      elif [ "${FRAG_NEXT:-0}" = 1 ]; then EXTRA_FRAGS+=("$a"); FRAG_NEXT=0; fi ;;
  esac
done
[ "$PAGES" = 4k ] || [ "$PAGES" = 16k ] || die "页大小只能是 4k 或 16k"

VER="${BASE_IN#v}"
if [ -n "$TREE_OVERRIDE" ]; then TREE="$TREE_OVERRIDE"; else TREE="$ROOT/trees/linux-$VER"; fi
OUT="$ROOT/out/config-$PAGES.config"
mkdir -p "$ROOT/out"

BASE_CFG="$ROOT/configs/myron-6.12-stock.4k.config"
[ -f "$BASE_CFG" ] || die "缺设备配置 $BASE_CFG"

FRAGS=()
if [ "$PAGES" = 16k ]; then
  FRAGS+=("$ROOT/configs/fragment-16k.config")
fi
[ "$CI" = 1 ] && FRAGS+=("$ROOT/configs/fragment-ci.config")
[ "${#EXTRA_FRAGS[@]}" -gt 0 ] && FRAGS+=("${EXTRA_FRAGS[@]}")

log "合并: $BASE_CFG ${FRAGS[*]:-（无 fragment）} -> $OUT"
python3 "$ROOT/scripts/config_merge.py" "$BASE_CFG" "${FRAGS[@]}" -o "$OUT"

if [ "$RESOLVE" = 1 ]; then
  [ -f "$TREE/Makefile" ] || die "找不到内核树 $TREE，先跑 scripts/fetch-base.sh $BASE_IN"
  cp "$OUT" "$TREE/.config"
  log "在 $TREE 里跑 olddefconfig（需要交叉编译器，本地不跑就省略 --resolve）"
  ( cd "$TREE" && make ARCH=arm64 LLVM=1 olddefconfig )
  cp "$TREE/.config" "$ROOT/out/config-$PAGES.resolved.config"
  log "解析后的配置: out/config-$PAGES.resolved.config"
fi

log "完成: $OUT"
