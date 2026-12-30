#!/usr/bin/env python3
"""把 fragment 覆盖到基础 .config 上（纯文本合并，不运行 Kconfig）。

用法: python3 config_merge.py base.config frag1.config [frag2.config ...] -o out.config
"""
import argparse
import re
import sys

LINE = re.compile(r'^(CONFIG_[A-Za-z0-9_]+)=(.*)$')
UNSET = re.compile(r'^# (CONFIG_[A-Za-z0-9_]+) is not set$')


def load_base(path):
    order, vals = [], {}
    with open(path, encoding='utf-8', errors='replace') as f:
        for raw in f:
            line = raw.rstrip('\n')
            m = LINE.match(line)
            if m:
                key, val = m.group(1), m.group(2)
                if key not in vals:
                    order.append(key)
                vals[key] = val
                continue
            m = UNSET.match(line)
            if m:
                key = m.group(1)
                if key not in vals:
                    order.append(key)
                vals[key] = None
    return order, vals


def apply_fragment(order, vals, path, stats):
    with open(path, encoding='utf-8', errors='replace') as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            m = LINE.match(line)
            if m:
                key, val = m.group(1), m.group(2)
                if val == 'n':
                    vals[key] = None
                else:
                    vals[key] = val
                if key not in order:
                    order.append(key)
                stats['set'] += 1
                continue
            m = UNSET.match(line)
            if m:
                key = m.group(1)
                vals[key] = None
                if key not in order:
                    order.append(key)
                stats['set'] += 1
                continue
            print(f'  忽略无法识别的行: {line}', file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base')
    ap.add_argument('fragments', nargs='*')
    ap.add_argument('-o', '--output', required=True)
    args = ap.parse_args()

    order, vals = load_base(args.base)
    stats = {'set': 0}
    for frag in args.fragments:
        apply_fragment(order, vals, frag, stats)

    with open(args.output, 'w', encoding='utf-8') as f:
        f.write('# 由 scripts/config_merge.py 生成，禁止手改；改 configs/fragment-*.config\n')
        for key in order:
            val = vals[key]
            if val is None:
                f.write(f'# {key} is not set\n')
            else:
                f.write(f'{key}={val}\n')
    print(f'写出 {args.output}: {len(order)} 个配置项，fragment 覆盖 {stats["set"]} 处')


if __name__ == '__main__':
    main()
