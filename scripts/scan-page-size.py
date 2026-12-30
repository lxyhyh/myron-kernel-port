#!/usr/bin/env python3
"""扫描代码里的页大小假设，输出 markdown 或 JSON。

用法:
  python3 scripts/scan-page-size.py [目录] [--json] [--max-samples N]

分类规则（启发式，不是编译器）：
  hardcode4096  直接写死 4096（最可疑）
  page_arith    用 PAGE_SIZE 做加减/对齐
  page_shift    用 PAGE_SHIFT / >> 12
  page_alloc    PAGE_SIZE 传给分配函数（一般安全）
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

EXT = ('.c', '.h', '.S', '.dts', '.dtsi')
SKIP_DIRS = {'.git', 'out', 'include/config'}

RE_4096 = re.compile(r'\b4096\b')
RE_PAGE = re.compile(r'\bPAGE_SIZE\b')
RE_SHIFT = re.compile(r'\bPAGE_SHIFT\b|>>\s*12\b')
RE_ALLOC = re.compile(r'\b(kmalloc|kzalloc|vmalloc|alloc_pages|__get_free_pages|dma_alloc_)')


def classify(line):
    if RE_4096.search(line):
        return 'hardcode4096'
    if RE_SHIFT.search(line):
        return 'page_shift'
    if RE_PAGE.search(line) and RE_ALLOC.search(line):
        return 'page_alloc'
    if RE_PAGE.search(line):
        return 'page_arith'
    return None


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('out')]
        for name in filenames:
            if name.endswith(EXT):
                yield os.path.join(dirpath, name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', nargs='?', default=None)
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--max-samples', type=int, default=3)
    args = ap.parse_args()

    root = args.root
    if root is None:
        here = os.path.dirname(os.path.abspath(__file__))
        root = os.path.join(here, '..', 'trees', 'myron-w-oss')
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        raise SystemExit(f'目录不存在: {root}（先跑 scripts/fetch-vendor.sh）')

    cats = Counter()
    files_by_cat = defaultdict(set)
    dir_hits = Counter()
    samples = defaultdict(list)
    file_hits = Counter()

    for path in walk(root):
        rel = os.path.relpath(path, root)
        try:
            with open(path, encoding='utf-8', errors='replace') as fh:
                for lineno, line in enumerate(fh, 1):
                    cat = classify(line)
                    if not cat:
                        continue
                    cats[cat] += 1
                    files_by_cat[cat].add(rel)
                    dir_hits[rel.split(os.sep)[0]] += 1
                    file_hits[rel] += 1
                    if len(samples[cat]) < args.max_samples * 10:
                        samples[cat].append((rel, lineno, line.strip()[:160]))
        except OSError:
            continue

    data = {
        'root': root,
        'total_hits': sum(cats.values()),
        'files_touched': len(set().union(*files_by_cat.values()) if files_by_cat else set()),
        'categories': {k: {'hits': v, 'files': len(files_by_cat[k])} for k, v in cats.items()},
        'top_dirs': dir_hits.most_common(15),
        'top_files': file_hits.most_common(20),
    }

    if args.json:
        json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
        print()
        return

    print('# 页大小假设扫描报告')
    print()
    print(f'- 扫描目录: `{os.path.relpath(root)}`')
    print(f'- 命中总数: **{data["total_hits"]}**，涉及文件 **{data["files_touched"]}**')
    print()
    print('## 分类')
    print()
    print('| 类别 | 命中 | 文件 | 含义 |')
    print('| --- | --- | --- | --- |')
    meaning = {
        'hardcode4096': '写死 4096，16K 下最可能出错',
        'page_shift': 'PAGE_SHIFT / >>12，页大小变化即失效',
        'page_arith': 'PAGE_SIZE 参与运算/对齐，需逐处确认',
        'page_alloc': '按页分配缓冲，通常安全',
    }
    for cat in ['hardcode4096', 'page_shift', 'page_arith', 'page_alloc']:
        c = data['categories'].get(cat)
        if c:
            print(f'| {cat} | {c["hits"]} | {c["files"]} | {meaning[cat]} |')
    print()
    print('## 热点目录')
    print()
    print('| 目录 | 命中 |')
    print('| --- | --- |')
    for d, n in data['top_dirs']:
        print(f'| {d} | {n} |')
    print()
    print('## 最需要注意的文件（按命中数）')
    print()
    for rel, n in data['top_files'][:15]:
        print(f'- `{rel}`：{n} 处')
    print()
    print('## 样例（前几处硬编码 4096）')
    print()
    for rel, lineno, text in samples.get('hardcode4096', [])[:args.max_samples * 3]:
        print(f'- `{rel}:{lineno}`  `{text}`')
    print()
    print('> 说明：启发式分类，只用于排优先级；是否真的错误要结合上下文与编译结果判断。')


if __name__ == '__main__':
    main()
