#!/usr/bin/env bash
# 换基线风险评估：新基线能不能被现有补丁/配置吃下。
# 用法: bash scripts/upgrade-report.sh v8.3 > reports/upgrade-v8.3.md
source "$(dirname "$0")/lib.sh"

NEW="${1:?用法: upgrade-report.sh <新基线，如 v8.3>}"
NVER="${NEW#v}"
NTREE="$ROOT/trees/linux-$NVER"
[ -f "$NTREE/Makefile" ] || die "先跑 scripts/fetch-base.sh $NEW"

REPORT="$ROOT/reports"; mkdir -p "$REPORT"

echo "# 升级评估: $BASE_VER -> $NEW"
echo
echo "生成时间: $(date -Iseconds)"
echo
echo "## 候选基线"
echo
grep -E '^(VERSION|PATCHLEVEL|SUBLEVEL)' "$NTREE/Makefile" | sed 's/^/- /'
echo
echo "## 补丁可应用性"
echo
echo "| 补丁 | 结果 |"
echo "| --- | --- |"
bad=0; total=0
for dir in "$ROOT"/patches/*/; do
  [ -f "$dir/series" ] || continue
  while read -r name; do
    file="$dir$name"
    total=$((total + 1))
    if [ -f "$file" ] && git -C "$NTREE" apply --check "$file" 2>/dev/null; then
      echo "| $(basename "$dir")/$name | 可应用 |"
    else
      echo "| $(basename "$dir")/$name | **冲突/缺失** |"
      bad=$((bad + 1))
    fi
  done < <(series_patches "$dir")
done
echo
echo "补丁合计 $total，冲突 $bad。"
echo
echo "## 配置片段"
echo
for cfg in "$ROOT"/configs/fragment-*.config; do
  [ -f "$cfg" ] || continue
  echo "- \`$(basename "$cfg")\`: $(grep -c '^CONFIG_' "$cfg" || true) 项"
done
echo
echo "## 结论（人工填写）"
echo
echo "- [ ] 冲突补丁已逐个评估"
echo "- [ ] 新内核 API 改动影响清单已确认"
echo "- [ ] CI 两种页大小都跑过"
