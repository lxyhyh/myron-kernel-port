#!/usr/bin/env bash
# 厂商驱动移植探针：把 qcom/opensource/<module> 拷到 ACK 树外挂目录，
# 用 ACK 作为 KERNEL_SRC 尝试 out-of-tree 编译，输出报错用于逐个修 API。
# 用法: bash scripts/vendor-probe.sh <module> [额外 KBUILD_OPTIONS ...]
source "$(dirname "$0")/lib.sh"

MOD="${1:?用法: vendor-probe.sh <module> [CONFIG_X=m ...]}"; shift || true
SRC=""
for cand in "$ROOT/trees/sm8850-modules/qcom/opensource/$MOD" \
            "$ROOT/trees/platform/sm8850-modules/qcom/opensource/$MOD"; do
  [ -d "$cand" ] && { SRC="$cand"; break; }
done
[ -n "$SRC" ] || die "找不到厂商源码 $MOD，先跑 scripts/fetch-platform.sh --vendor"
ACK="$ROOT/trees/ack-7.3"
[ -d "$ACK/.git" ] || die "先跑 scripts/fetch-ack.sh"
# 内核符号表：没有完整构建时用空文件，modpost 只警告（源码级验证）
[ -f "$ACK/Module.symvers" ] || : > "$ACK/Module.symvers"

DST="$ACK/vendor/qcom/$MOD"
rm -rf "$DST"
mkdir -p "$(dirname "$DST")"
cp -a "$SRC" "$DST"
log "源码已拷到 $DST"

if [ -f "$ROOT/scripts/vendor-fixups/common.py" ]; then
  log "应用通用 7.3 修补"
  python3 "$ROOT/scripts/vendor-fixups/common.py" "$DST"
fi

if [ -f "$ROOT/scripts/vendor-fixups/$MOD.py" ]; then
  log "应用 7.3 兼容修补: $MOD"
  python3 "$ROOT/scripts/vendor-fixups/$MOD.py" "$DST"
fi

# 汇入厂商头文件（display 等依赖 soc/qcom 与 mm-drivers 的公共头）
for d in "$ROOT/trees/sm8850-socrepo/include" "$ROOT/trees/kernel-sm8850/include"; do
  [ -d "$d" ] && cp -rn "$d/." "$ACK/include/" 2>/dev/null || true
  [ -d "$d" ] && cp -rf "$d/." "$ACK/include/" 2>/dev/null || true
done
if [ -d "$ROOT/trees/sm8850-modules/qcom/opensource" ]; then
  for d in $(find "$ROOT/trees/sm8850-modules/qcom/opensource" -maxdepth 5 -type d \( -name include -o -name inc \) 2>/dev/null); do
    cp -rn "$d/." "$ACK/include/" 2>/dev/null || true
  done
fi
if [ -f "$ROOT/scripts/vendor-shims/governor.h" ]; then cp "$ROOT/scripts/vendor-shims/governor.h" "$ACK/include/governor.h" 2>/dev/null || true; cp "$ROOT/scripts/vendor-shims/governor.h" "$DST/governor.h" 2>/dev/null || true; fi
log "governor.h 就绪: $(ls -l "$DST/governor.h" 2>/dev/null | wc -l)"
log "厂商头文件已汇入 $ACK/include"
# 外部模块构建只处理 obj-m；厂商树里大量 obj-y（原本入树编译），这里统一改成 obj-m
find "$DST" -name Kbuild -o -name Makefile | while read -r f; do
  sed -i -E '/^[[:space:]]*obj-y[[:space:]]*:?\+?=[[:space:]]*\.\/?[[:space:]]*$/d; s/^([[:space:]]*)obj-y([[:space:]]*:?\+?=)/\1obj-m\2/' "$f"
done

# 厂商 Kbuild 普遍依赖 <子系统>_ROOT 变量指向源码根（如 SYNX_ROOT/DISPLAY_ROOT/TOUCH_ROOT）
PREFIX=$(echo "$MOD" | cut -d- -f1 | tr "[:lower:]" "[:upper:]" | tr "-" "_")
case "$MOD" in
  securemsm-kernel|securemsm) ROOTVAR="SSG_MODULE_ROOT=$DST" ;;
  *) ROOTVAR="${PREFIX}_ROOT=$DST" ;;
esac
log "ROOT 变量: $ROOTVAR"

CFGS="$ROOTVAR TARGET_SUPPORT=genericarmv8"
export KBUILD_OPTIONS="$CFGS"
DEFS=""
for c in "$@"; do
  CFGS="$CFGS $c"
  k="${c%%=*}"; v="${c#*=}"
  [ "$v" = "m" ] && DEFS="$DEFS -D$k=1"
done

LOG="$ROOT/out/vendor-probe-$MOD.log"
mkdir -p "$ROOT/out"
log "用 ACK 编 $MOD（日志 $LOG）"
( cd "$DST" && make -k -C "$DST" KERNEL_SRC="$ACK" M="$DST" ARCH=arm64 LLVM=1 \
    KCFLAGS="-Wno-missing-prototypes -Wno-array-bounds -Wno-format $DEFS -ferror-limit=100" KBUILD_MODPOST_WARN=1 \
    modules ) 2>&1 | tee "$LOG" | tail -80 || true

cc_count=$(grep -c 'CC \[M\]' "$LOG" 2>/dev/null || true)
if [ "${cc_count:-0}" = "0" ]; then
  log "结果: 编译失败（没有任何文件被编译，检查 obj-y→obj-m / 配置）"
  exit 1
fi

# 编译器错误才算失败；modpost 的符号警告在外部模块构建里很常见（缺内核符号表），不影响源码级结论
if grep -qE 'error:' "$LOG"; then
  log "结果: 编译失败，见日志 $LOG"
  exit 1
fi
if grep -q "unresolved symbol warnings\|undefined!" "$LOG"; then
  log "结果: 源码编译通过（modpost 有未解析符号警告，未产出 .ko；需内核符号表/入树构建）"
else
  log "结果: 编译通过（$MOD）"
fi