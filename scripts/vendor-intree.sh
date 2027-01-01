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

if [ "${VENDOR_AS_MODULES:-0}" = "1" ]; then printf 'obj-m += qcom/\n' > "$ACK/vendor/Kbuild"; else printf 'obj-y += qcom/\n' > "$ACK/vendor/Kbuild"; fi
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
  # 厂商 Kbuild 里的 obj-y += ./ 会让 7.3 的 kbuild 无限递归，删掉
  find "$dst" -name Kbuild -exec sed -i '/^[[:space:]]*obj-y[[:space:]]*+=[[:space:]]*\.\/[[:space:]]*$/d' {} + 2>/dev/null || true
  if [ "${VENDOR_AS_MODULES:-0}" = "1" ]; then
    find "$dst" -name Kbuild -o -name Makefile | while read -r f; do
      sed -i -E '/^[[:space:]]*obj-y[[:space:]]*:?\+?=[[:space:]]*\.\/?[[:space:]]*$/d; s/^([[:space:]]*)obj-y([[:space:]]*:?\+?=)/\1obj-m\2/' "$f"
    done
    grep -rhoE 'obj-\$\((CONFIG_[A-Z0-9_]+)\)' "$dst" --include=Kbuild --include=Makefile 2>/dev/null \
      | sed -E 's/.*\((CONFIG_[A-Z0-9_]+)\).*/\1=m/' | sort -u > "$ACK/vendor/qcom/$m.configs" || true
    touch "$ACK/vendor/qcom/$m.configs"
    while read -r sym; do grep -rqE "^config $sym$" "$ACK/drivers/Kconfig" "$ACK/sound/Kconfig" "$ACK/net/Kconfig" "$ACK/arch" "$ACK/fs/Kconfig" "$ACK/kernel" "$ACK/mm" "$ACK/security" "$ACK/crypto" "$ACK/lib" 2>/dev/null || echo "$sym"; done < "$ACK/vendor/qcom/$m.configs" > "$ACK/vendor/qcom/$m.configs.vendor"
    # 模块模式下把 obj-$(CONFIG_X) 全部改为 obj-m：避免配置开关不生效导致模块缺失
    find "$dst" -name Kbuild -o -name Makefile | while read -r f2; do
      sed -i -E 's/^([[:space:]]*)obj-\$\(CONFIG_[A-Za-z0-9_]+\)([[:space:]]*\+?=)/\1obj-m\2/' "$f2"
    done
    python3 "$ROOT/scripts/dedupe-kbuild.py" "$dst" >/dev/null 2>&1 || true
    log "已转换为模块构建: $m（配置开关 $(wc -l < "$ACK/vendor/qcom/$m.configs") 个）"
  fi
  log "已入树: vendor/qcom/$m"
done

# 生成 vendor/qcom/Kbuild，把各模块目录纳入构建
{
  echo '# 自动生成：厂商子系统入树入口'
  echo "subdir-ccflags-y += -Wno-unused-function -Wno-missing-prototypes -Wno-array-bounds -Wno-format -include ${ACK}/vendor/qcom/compat73.h"
  for m in "${MODULES[@]}"; do
    if [ "${VENDOR_AS_MODULES:-0}" = "1" ]; then echo "obj-m += $m/"; else echo "obj-y += $m/"; fi
  done
} > "$ACK/vendor/qcom/Kbuild"

# 顶层 Makefile 加 core-y += vendor/（必须插在 vmlinux-deps 计算之前）
sed -i '/^core-y += vendor\//d' "$ACK/Makefile"
if ! grep -q '^core-y += vendor/' "$ACK/Makefile"; then
  sed -i '0,/^core-y += kernel\/ mm\/ fs\/ ipc\/ security\/ crypto\/ block\//s//&\ncore-y += vendor\//' "$ACK/Makefile"
  grep -n '^core-y' "$ACK/Makefile" | head -5
  log "ACK Makefile 已在 core-y 主行后插入 vendor/"
fi

# 根 Kbuild 加 obj-y += vendor/（这是 7.3 统一构建真正遍历目录的地方）
sed -i '/^obj-[ym][[:space:]]*+= vendor\//d' "$ACK/Kbuild"
if ! grep -q '^obj-[ym][[:space:]]*+= vendor/' "$ACK/Kbuild"; then
  if [ "${VENDOR_AS_MODULES:-0}" = "1" ]; then sed -i '/^obj-y[[:space:]]*+= crypto\//a obj-m += vendor/' "$ACK/Kbuild"; else sed -i '/^obj-y[[:space:]]*+= crypto\//a obj-y += vendor/' "$ACK/Kbuild"; fi
  grep -n 'vendor/' "$ACK/Kbuild"
fi

# 把厂商内核头（kernel-sm8850/socrepo）补进 ACK（qti-regmap-debugfs.h 等）
if [ -d "$ROOT/trees/kernel-sm8850/include" ]; then cp -rn "$ROOT/trees/kernel-sm8850/include/." "$ACK/include/" 2>/dev/null || true; fi
if [ -d "$ROOT/trees/sm8850-socrepo/include" ]; then cp -rn "$ROOT/trees/sm8850-socrepo/include/." "$ACK/include/" 2>/dev/null || true; fi

# 生成合成 Kconfig：把厂商 Kbuild 用到的 CONFIG_* 定义成 tristate 默认 m
if ls "$ACK"/vendor/qcom/*.configs >/dev/null 2>&1; then
  {
    echo 'menu "Vendor drivers (auto)"'
    cat "$ACK"/vendor/qcom/*.configs | sed 's/=m$//' | sort -u | while read -r sym; do
      [ -z "$sym" ] && continue
      grep -rqE "^config $sym$" "$ACK/drivers/Kconfig" "$ACK/sound/Kconfig" "$ACK/net/Kconfig" 2>/dev/null && continue
      echo "config $sym"
      echo "	tristate \"Vendor $sym\""
      echo "	default m"
      echo
    done
    echo 'endmenu'
  } > "$ACK/vendor/qcom/Kconfig.auto"
  if ! grep -q 'source "vendor/qcom/Kconfig.auto"' "$ACK/drivers/Kconfig"; then
    printf '\nsource "vendor/qcom/Kconfig.auto"\n' >> "$ACK/drivers/Kconfig"
  fi
  log "已生成 vendor Kconfig.auto"
fi
log "入树完成: ${MODULES[*]}"