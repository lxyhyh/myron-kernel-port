#!/usr/bin/env bash
# 通过 GitHub API 推送本地改动（github.com:443 不可达时的替代方案）。
# 用法: bash scripts/gh-sync.sh "commit message"
set -euo pipefail
cd "$(dirname "$0")/.."
MSG="${1:-sync: update from local}"
REPO=$(gh repo view --json nameWithOwner -q .nameWithOwner 2>/dev/null || true)
[ -n "$REPO" ] || { echo '需要 gh 登录'; exit 1; }

git fetch origin main --quiet 2>/dev/null || true
BASE=origin/main

# 收集相对远端的变更（新增/修改/删除）
git diff --name-status "$BASE"..HEAD > /tmp/gh-sync.list || true
if [ ! -s /tmp/gh-sync.list ]; then echo '没有需要同步的文件'; git status --short | head; exit 0; fi

count=0
while IFS=$'\t' read -r st path; do
  case "$st" in
    A|M|T)
      b64=$(base64 -w0 "$path")
      sha=$(gh api "repos/$REPO/contents/$path" -q .sha 2>/dev/null || true)
      if [ -n "$sha" ]; then
        gh api "repos/$REPO/contents/$path" -X PUT \
          -f message="$MSG" -f content="$b64" -f sha="$sha" -f branch=main >/dev/null
      else
        gh api "repos/$REPO/contents/$path" -X PUT \
          -f message="$MSG" -f content="$b64" -f branch=main >/dev/null
      fi
      echo "同步: $path"; count=$((count+1));;
    D)
      sha=$(gh api "repos/$REPO/contents/$path" -q .sha 2>/dev/null || true)
      if [ -n "$sha" ]; then
        gh api "repos/$REPO/contents/$path" -X DELETE -f message="$MSG" -f sha="$sha" -f branch=main >/dev/null
        echo "删除: $path"; count=$((count+1))
      fi;;
  esac
done < /tmp/gh-sync.list

echo "完成，共同步 $count 个文件"
