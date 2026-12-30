#!/usr/bin/env bash
# 拉取（或复用）Linux 主线源码树，默认版本取 configs/base-version。
# 用法: bash scripts/fetch-base.sh [v7.3]
source "$(dirname "$0")/lib.sh"

VER_IN="${1:-$BASE_VER}"
VER="${VER_IN#v}"
DST="$ROOT/trees/linux-$VER"

if [ -f "$DST/Makefile" ]; then
  log "已存在: $DST ($(grep -m1 '^VERSION' "$DST/Makefile") )"
  exit 0
fi

mkdir -p "$ROOT/trees"
need python3

log "下载 linux-$VER（清华/中科大/阿里云/CDN 依次尝试）"
python3 - "$VER" "$ROOT/trees" <<'PY'
import sys, os, urllib.request, shutil, tarfile

ver, trees = sys.argv[1], sys.argv[2]
override = os.environ.get('KERNEL_TARBALL_URL')
urls = [override] if override else [
    f'https://mirrors.tuna.tsinghua.edu.cn/kernel/v{ver.split(".")[0]}.x/linux-{ver}.tar.xz',
    f'https://mirrors.ustc.edu.cn/kernel/v{ver.split(".")[0]}.x/linux-{ver}.tar.xz',
    f'https://mirrors.aliyun.com/linux-kernel/v{ver.split(".")[0]}.x/linux-{ver}.tar.xz',
    f'https://cdn.kernel.org/pub/linux/kernel/v{ver.split(".")[0]}.x/linux-{ver}.tar.xz',
]
out = os.path.join(trees, f'linux-{ver}.tar.xz')
last = None
for u in urls:
    try:
        print(f'  try {u}', flush=True)
        with urllib.request.urlopen(u, timeout=60) as r, open(out, 'wb') as f:
            shutil.copyfileobj(r, f, 4 * 1024 * 1024)
        print(f'  ok {os.path.getsize(out)/1e6:.0f} MB', flush=True)
        break
    except Exception as e:
        last = e
        print(f'  fail: {e}', flush=True)
        if os.path.exists(out):
            os.remove(out)
else:
    raise SystemExit(f'全部镜像失败: {last}')

dst = os.path.join(trees, f'linux-{ver}')
tmp = dst + '.extract'
shutil.rmtree(tmp, ignore_errors=True)
with tarfile.open(out) as t:
    t.extractall(tmp, filter='data')
inner = os.path.join(tmp, f'linux-{ver}')
os.replace(inner, dst)
shutil.rmtree(tmp, ignore_errors=True)
print('extracted ->', dst)
PY

grep -m1 '^VERSION' "$DST/Makefile" >/dev/null || die "解压后找不到 Makefile"
log "完成: $DST（$(sed -n '1,3p' "$DST/Makefile" | tr '\n' ' ')）"
