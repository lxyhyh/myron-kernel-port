#!/usr/bin/env python3
"""camera-kernel 的 7.3 适配。"""
import os, sys
root = sys.argv[1]
def rw(rel, fn):
    p = os.path.join(root, rel)
    if not os.path.exists(p): return
    s = open(p, encoding='utf-8', errors='replace').read()
    n = fn(s)
    if n != s: open(p, 'w', encoding='utf-8').write(n)

SHIM = ('/* 7.3 shim: legacy struct gpio 已从内核移除 */\n'
        '#ifndef MYRON_STRUCT_GPIO_DEFINED\n'
        '#define MYRON_STRUCT_GPIO_DEFINED\n'
        'struct gpio {\n\tunsigned gpio;\n\tunsigned long flags;\n\tconst char *label;\n};\n'
        '#endif\n')

def gpio(s):
    if 'struct gpio {' in s or 'MYRON_STRUCT_GPIO_DEFINED' in s:
        return s
    return SHIM + s
for rel in ['drivers/cam_sensor_module/cam_res_mgr/cam_res_mgr_api.h', 'drivers/cam_utils/cam_soc_util.c']:
    rw(rel, gpio)
print('camera fixups done')
