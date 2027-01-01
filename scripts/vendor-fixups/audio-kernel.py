#!/usr/bin/env python3
"""audio-kernel 的 7.3 适配。"""
import os, re, sys
root = sys.argv[1]
def rw(rel, fn):
    p = os.path.join(root, rel)
    if not os.path.exists(p): return
    s = open(p, encoding='utf-8', errors='replace').read()
    n = fn(s)
    if n != s: open(p, 'w', encoding='utf-8').write(n)

def stub_fix(s):
    # 厂商 stub 分支写成 `static inline ...);` + `{`，7.3 clang 直接语法错误
    return re.sub(r'(static inline [^;{}]+\));\n\{', r'\1\n{', s)
rw('include/asoc/wcd-irq.h', stub_fix)
print('audio fixups done')
