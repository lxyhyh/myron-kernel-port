#!/usr/bin/env python3
"""把设备 /vendor/lib/modules 里的 .ko 与本地源码树做匹配，分三级：
  ack       —— ACK 公共内核里有源码（主线驱动/基础模块）
  vendor    —— 厂商模块源码仓（sm8850-modules / vendor overlay）里有源码
  overlay   —— 只在小米 overlay（myron-w-oss / kernel-sm8850）里出现
  unknown   —— 找不到源码（多为小米私有模块，需要逆向或保留原 .ko）

用法: python3 scripts/classify-modules.py [--list evidence/device-modules.txt] [--json out.json]
"""
import argparse, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREES = {
    'ack': os.path.join(ROOT, 'trees', 'ack-7.3'),
    'vendor_modules': os.path.join(ROOT, 'trees', 'sm8850-modules'),
    'vendor_overlay': os.path.join(ROOT, 'trees', 'kernel-sm8850'),
    'xiaomi_overlay': os.path.join(ROOT, 'trees', 'myron-w-oss'),
}

OBJ_RE = re.compile(r'^\s*(?:obj-\$\([A-Z0-9_]+\)|obj-m|obj-y|\S+-m|\S+-y)\s*\+?=\s*([A-Za-z0-9_.\-]+)\.o')
MODULE_NAME_RE = re.compile(r'^\s*MODULE_NAME\s*:?=\s*([A-Za-z0-9_.\-]+)')
SRC_HINT_RE = re.compile(r'^\s*(?:obj-\$\([A-Z0-9_]+\)|obj-m|obj-y|\S+-m|\S+-y)\s*\+?=\s*([A-Za-z0-9_.\-]+)\.o')

SUBSYSTEM_HINTS = [
    ('camera', ['camera', 'cam_', 'spectra', 'eva', 'cvp', 'flash']),
    ('display', ['msm_drm', 'display', 'dsi', 'dp_', 'sde']),
    ('gpu', ['kgsl', 'gpu', 'adreno']),
    ('audio', ['audio', 'aw88', 'swr', 'mbhc', 'wcd', 'lpass', 'adsp', 'q6', 'wsa']),
    ('wlan', ['wlan', 'cnss', 'qca', 'wifi']),
    ('bluetooth', ['bt', 'bluetooth', 'btfm']),
    ('storage', ['ufs', 'ufshcd', 'sdhci', 'nand', 'mmc']),
    ('usb', ['usb', 'dwc3', 'role', 'pd_', 'typec', 'altmode']),
    ('power', ['battery', 'charger', 'pmic', 'regulator', 'power', 'qti_batt']),
    ('thermal', ['thermal', 'cooling']),
    ('sensors', ['sensor', 'ssc', 'slpi', 'stm', 'vl53', 'icm', 'akm']),
    ('touch', ['touch', 'nt36', 'goodix', 'focal']),
    ('modem', ['rmnet', 'mhi', 'qmi', 'modem', 'ipa', 'glink', 'smem']),
    ('security', ['qsee', 'smcinvoke', 'tz', 'tee', 'crypto', 'keymaster']),
    ('dma/heap', ['dma', 'heap', 'iommu', 'smmu', 'mem']),
    ('network', ['eth', 'net', 'bpf']),
    ('xiaomi-private', ['mi_', 'millet', 'minet', 'miui', 'xiaomi', 'migt', 'sla', 'cpq', 'binderinfo', 'nanosic']),
]


def module_names_from_tree(root):
    names = set()
    if not os.path.isdir(root):
        return names
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ('.git', 'out') and not d.startswith('out')]
        bazel = [f for f in filenames if f in ('BUILD.bazel', 'BUILD') or f.endswith('.bzl')]
        if 'Makefile' not in filenames and 'Kbuild' not in filenames and not bazel:
            continue
        for f in bazel:
            p = os.path.join(dirpath, f)
            try:
                with open(p, encoding='utf-8', errors='replace') as fh:
                    for line in fh:
                        m = re.search(r'\bname\s*=\s*"([A-Za-z0-9_.\-]+)"', line)
                        if m:
                            names.add(m.group(1))
            except OSError:
                pass
        for mf in ('Makefile', 'Kbuild'):
            p = os.path.join(dirpath, mf)
            if not os.path.exists(p):
                continue
            try:
                with open(p, encoding='utf-8', errors='replace') as fh:
                    for line in fh:
                        m = OBJ_RE.match(line)
                        if m:
                            names.add(m.group(1))
                        m = MODULE_NAME_RE.match(line)
                        if m:
                            names.add(m.group(1))
            except OSError:
                pass
    return names


def subsystem(name):
    low = name.lower()
    for sub, keys in SUBSYSTEM_HINTS:
        if any(k in low for k in keys):
            return sub
    return 'other'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', default=os.path.join(ROOT, 'evidence', 'device-modules.txt'))
    ap.add_argument('--json')
    args = ap.parse_args()

    with open(args.list, encoding='utf-8') as fh:
        mods = [l.strip()[:-3] for l in fh if l.strip().endswith('.ko')]
    mods = sorted(set(mods))

    index = {k: module_names_from_tree(v) for k, v in TREES.items()}
    for k, v in index.items():
        print(f'# 源码索引 {k}: {len(v)} 个模块名', file=sys.stderr)

    def variants(n):
        out = {n}
        if n.endswith('_dlkm'):
            out.add(n[:-5])
        out.add(n.replace('-', '_'))
        if n.endswith('_dlkm'):
            out.add(n[:-5].replace('-', '_'))
        return out

    rows = []
    for name in mods:
        vs = variants(name)
        level = 'unknown'
        if any(v in index['ack'] for v in vs):
            level = 'ack'
        elif any(v in index['vendor_modules'] or v in index['vendor_overlay'] for v in vs):
            level = 'vendor'
        elif any(v in index['xiaomi_overlay'] for v in vs):
            level = 'overlay'
        rows.append({'module': name, 'level': level, 'subsystem': subsystem(name)})

    counts = {}
    for r in rows:
        counts[r['level']] = counts.get(r['level'], 0) + 1

    print(f'# 设备模块总数: {len(rows)}')
    print('# 分级: ' + ', '.join(f'{k}={v}' for k, v in sorted(counts.items())))
    print()
    print('| 模块 | 分级 | 子系统 |')
    print('| --- | --- | --- |')
    for r in rows:
        print(f"| {r['module']} | {r['level']} | {r['subsystem']} |")

    if args.json:
        with open(args.json, 'w', encoding='utf-8') as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()