#!/usr/bin/env bash
# 把厂商子系统以“入树”方式放进 ACK 树（用于目录级 obj-y 的模块：audio/dataipa/wlan）。
# 用法: VENDOR_AS_MODULES=1 bash scripts/vendor-intree.sh <module> [module...]
source "$(dirname "$0")/lib.sh"

ACK="$ROOT/trees/ack-7.3"
SRCROOT="$ROOT/trees/sm8850-modules/qcom/opensource"
[ -d "$ACK/.git" ] || die "先跑 scripts/fetch-ack.sh"
[ -d "$SRCROOT" ] || die "先跑 scripts/fetch-platform.sh --vendor"

MODULES=("$@")
[ ${#MODULES[@]} -gt 0 ] || die "至少给一个模块名，如 audio-kernel"

mkdir -p "$ACK/vendor/qcom"
cat > "$ACK/vendor/qcom/compat73.h" <<'HDR'
/* SPDX-License-Identifier: GPL-2.0 */
#ifndef __VENDOR_COMPAT73_H
#define __VENDOR_COMPAT73_H
#ifdef CONFIG_SND_SOC
#include <sound/soc.h>
static inline unsigned int snd_soc_component_read32(struct snd_soc_component *c, unsigned int reg)
{
	return snd_soc_component_read(c, reg);
}
#endif
#endif
HDR

# 顶层 vendor Kbuild
echo 'obj-y += qcom/' > "$ACK/vendor/Kbuild"

for m in "${MODULES[@]}"; do
  src="$SRCROOT/$m"; dst="$ACK/vendor/qcom/$m"
  [ -d "$src" ] || die "找不到厂商源码: $src"
  rm -rf "$dst"; cp -a "$src" "$dst"
  [ -f "$ROOT/scripts/vendor-fixups/common.py" ] && python3 "$ROOT/scripts/vendor-fixups/common.py" "$dst" >/dev/null 2>&1 || true
  [ -f "$ROOT/scripts/vendor-fixups/$m.py" ] && python3 "$ROOT/scripts/vendor-fixups/$m.py" "$dst" >/dev/null 2>&1 || true
  # 删除会造成 7.3 kbuild 无限递归的 obj-y += ./
  find "$dst" -name Kbuild -exec sed -i '/^[[:space:]]*obj-y[[:space:]]*+=[[:space:]]*\.\/[[:space:]]*$/d' {} + 2>/dev/null || true
  if [ "${VENDOR_AS_MODULES:-0}" = "1" ]; then
    find "$dst" \( -name Kbuild -o -name Makefile \) -print0 | while IFS= read -r -d '' f; do
      sed -i -E '/^[[:space:]]*obj-y[[:space:]]*:?\+?=[[:space:]]*\.\/?[[:space:]]*$/d; s/^([[:space:]]*)obj-y([[:space:]]*:?\+?=)/\1obj-m\2/' "$f"
    done
    # 平台配置来自厂商自己的 build/canoe.bzl（SM8850/canoe）
    if [ -f "$dst/build/canoe.bzl" ]; then
      grep -oE 'CONFIG_[A-Z0-9_]+' "$dst/build/canoe.bzl" | sort -u | sed 's/$/=y/' > "$ACK/vendor/qcom/$m.configs"
    else
      : > "$ACK/vendor/qcom/$m.configs"
    fi
    touch "$ACK/vendor/qcom/$m.configs"
    while read -r sym; do
      grep -rqE "^config $sym$" "$ACK/drivers/Kconfig" "$ACK/sound/Kconfig" "$ACK/net/Kconfig" "$ACK/arch" "$ACK/fs/Kconfig" "$ACK/kernel" "$ACK/mm" "$ACK/security" "$ACK/crypto" "$ACK/lib" 2>/dev/null || echo "$sym"
    done < "$ACK/vendor/qcom/$m.configs" > "$ACK/vendor/qcom/$m.configs.vendor"
    python3 "$ROOT/scripts/dedupe-kbuild.py" "$dst" >/dev/null 2>&1 || true
    if [ -f "$ROOT/scripts/vendor-flatten-kbuild.py" ]; then
      [ -f "$dst/Kbuild" ] && mv "$dst/Kbuild" "$dst/Kbuild.orig"
      python3 "$ROOT/scripts/vendor-flatten-kbuild.py" "$dst" "$ACK/vendor/qcom/$m.configs" "$dst/Kbuild" || true
    fi
    log "模块化: $m（平台配置 $(wc -l < "$ACK/vendor/qcom/$m.configs") 个）"
  fi
  # 无 Kbuild 的目录用其 Makefile 作为 Kbuild（kbuild 只读 Kbuild）
  find "$dst" -type d -exec sh -c '[ -f "$1/Makefile" ] && [ ! -f "$1/Kbuild" ] && cp "$1/Makefile" "$1/Kbuild"' _ {} \; 2>/dev/null || true
  log "已入树: vendor/qcom/$m"
done

# vendor/qcom/Kbuild
{
  echo '# 自动生成'
  echo "subdir-ccflags-y += -Wno-unused-function -Wno-missing-prototypes -Wno-array-bounds -Wno-format -include $ACK/vendor/qcom/compat73.h"
  for m in "${MODULES[@]}"; do
    if [ "${VENDOR_AS_MODULES:-0}" = "1" ]; then echo "obj-m += $m/"; else echo "obj-y += $m/"; fi
  done
} > "$ACK/vendor/qcom/Kbuild"

# 根 Kbuild 注入 vendor/
sed -i '/^obj-[ym][[:space:]]*+= vendor\//d' "$ACK/Kbuild"
if [ "${VENDOR_AS_MODULES:-0}" != "1" ] || [ "${VENDOR_INJECT:-0}" = "1" ]; then
sed -i '/^obj-y[[:space:]]*+= crypto\//a obj-y += vendor/' "$ACK/Kbuild"
grep -n 'vendor/' "$ACK/Kbuild" | head -2
fi

# 厂商内核头补进 ACK
[ -d "$ROOT/trees/kernel-sm8850/include" ] && cp -rn "$ROOT/trees/kernel-sm8850/include/." "$ACK/include/" 2>/dev/null || true
[ -d "$ROOT/trees/sm8850-socrepo/include" ] && cp -rn "$ROOT/trees/sm8850-socrepo/include/." "$ACK/include/" 2>/dev/null || true

# 合成 Kconfig（把平台配置里内核没有的符号定义成 tristate 默认 y）
if ls "$ACK"/vendor/qcom/*.configs >/dev/null 2>&1; then
  {
    echo 'menu "Vendor drivers (auto)"'
    cat "$ACK"/vendor/qcom/*.configs | sed -E 's/=.*$//' | sort -u | while read -r sym; do
      [ -z "$sym" ] && continue
      grep -rqE "^config $sym$" "$ACK/drivers" "$ACK/sound" "$ACK/net" "$ACK/arch" "$ACK/kernel" 2>/dev/null && continue
      printf 'config %s\n\ttristate "Vendor %s"\n\tdefault y\n\n' "$sym" "$sym"
    done
    echo 'endmenu'
  } > "$ACK/vendor/qcom/Kconfig.auto"
  grep -q 'source "vendor/qcom/Kconfig.auto"' "$ACK/drivers/Kconfig" || printf '\nsource "vendor/qcom/Kconfig.auto"\n' >> "$ACK/drivers/Kconfig"
  log "已生成 vendor Kconfig.auto"
fi

log "入树完成: ${MODULES[*]}"