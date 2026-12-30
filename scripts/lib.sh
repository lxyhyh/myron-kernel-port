#!/usr/bin/env bash
# 公共变量与函数；被其他脚本 source。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE_VER="$(cat "$ROOT/configs/base-version")"
TREE="$ROOT/trees/linux-${BASE_VER#v}"
VENDOR="$ROOT/trees/myron-w-oss"
VENDOR_BRANCH="myron-w-oss"
VENDOR_PIN="eb876f2d27b35f7358a48400872e01f5e4227fce"

log()  { printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*"; }
die()  { printf '错误: %s\n' "$*" >&2; exit 1; }

need() { command -v "$1" >/dev/null 2>&1 || die "缺少命令: $1"; }

# 取某个目录下 series 里的补丁列表（过滤注释与空行）
series_patches() {
  local dir="$1"
  [ -f "$dir/series" ] || return 0
  grep -vE '^[[:space:]]*(#|$)' "$dir/series"
}
