#!/usr/bin/env bash
# 输出厂商 overlay 构成（可复现 docs/07-vendor-overlay.md 的数字）。
source "$(dirname "$0")/lib.sh"

[ -d "$VENDOR/.git" ] || die "先跑 scripts/fetch-vendor.sh"
cd "$VENDOR"

echo "# 厂商 overlay 盘点"
echo
echo "提交: $(git log -1 --format='%H %s')"
echo
echo "文件数: $(git ls-files | wc -l)"
echo
echo '## 顶层目录'
echo
git ls-files | cut -d/ -f1 | sort | uniq -c | sort -rn | head -20 | awk '{printf "- %s: %s\n", $2, $1}'
echo
echo '## drivers 子目录 top'
echo
git ls-files drivers | cut -d/ -f2 | sort | uniq -c | sort -rn | head -20 | awk '{printf "- %s: %s\n", $2, $1}'
echo
echo '## 页大小相关'
echo
echo "- PAGE_SIZE 引用: $(grep -rIn 'PAGE_SIZE' --include='*.c' --include='*.h' . | wc -l)"
echo "- 硬编码 4096: $(grep -rIn '\b4096\b' --include='*.c' --include='*.h' . | wc -l)"
echo
echo '## KMI'
echo
echo "- files_gki_aarch64.txt: $(wc -l < files_gki_aarch64.txt) 行"
echo "- modules-lists: $(ls modules-lists | wc -l) 个清单"
