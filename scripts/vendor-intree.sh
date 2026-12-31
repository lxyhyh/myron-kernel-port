#!/usr/bin/env bash
# 把厂商子系统以“入树”方式放进 ACK 树（用于目录级 obj-y 的模块：audio/dataipa/wlan）。
# 用法: bash scripts/vendor-intree.sh <module> [module...]
source "$(dirname "$0")/lib.sh"

ACK="$ROOT/trees/ack-7.3"
SRCROOT="$ROOT/trees/sm8850-modules/qcom/opensource"
[ -d "$ACK/.git" ] || die "先跑 scripts/fetch-ack.sh"
[ -d "$SRCROOT" ] || die "先跑 scripts/fetch-platform.sh --vendor"

MODULES=("$@")
[ ${#MODULES[@]} -gt 0 ] || die "至少给一个模块名，如 audio-kernel"

mkdir -p "$ACK/vendor/qcom"
printf 'obj-y += qcom/\n' > "$ACK/vendor/Kbuild"
for m in "${MODULES[@]}"; do
  src="$SRCROOT/$m"
  dst="$ACK/vendor/qcom/$m"
  [ -d "$src" ] || die "找不到厂商源码: $src"
  rm -rf "$dst"
  cp -a "$src" "$dst"
  if [ -f "$ROOT/scripts/vendor-fixups/common.py" ]; then
    python3 "$ROOT/scripts/vendor-fixups/common.py" "$dst" >/dev/null || true
  fi
  if [ -f "$ROOT/scripts/vendor-fixups/$m.py" ]; then
    python3 "$ROOT/scripts/vendor-fixups/$m.py" "$dst" >/dev/null || true
  fi
  log "已入树: vendor/qcom/$m"
done

# 生成 vendor/qcom/Kbuild，把各模块目录纳入构建
{
  echo '# 自动生成：厂商子系统入树入口'
  for m in "${MODULES[@]}"; do echo "obj-y += $m/"; done
} > "$ACK/vendor/qcom/Kbuild"

# 顶层 Makefile 加 core-y += vendor/（幂等）
if ! grep -q '^core-y += vendor/' "$ACK/Makefile"; then
  printf '\ncore-y += vendor/\n' >> "$ACK/Makefile"
  log "ACK Makefile 已追加 core-y += vendor/"
fi

log "入树完成: ${MODULES[*]}"