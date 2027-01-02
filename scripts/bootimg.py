#!/usr/bin/env python3
'''最小 Android boot image v3/v4 打包/解包（无外部依赖，按 AOSP bootimg.h）。'''
import struct, sys
PAGE=4096
def parse(path):
    d=open(path,'rb').read()
    assert d[:8]==b'ANDROID!'
    ks,rs,osv,hsz=struct.unpack_from('<4I', d, 8)
    hv=struct.unpack_from('<I', d, 40)[0]
    cmd=d[44:44+512].split(b'\x00')[0]
    sig=struct.unpack_from('<I', d, 556)[0] if hv>=4 and len(d)>=560 else 0
    return dict(kernel_size=ks,ramdisk_size=rs,os_version=osv,header_size=hsz,header_version=hv,cmdline=cmd,signature_size=sig)
def pack(kernel,ramdisk,cmdline,out,os_version=0):
    cmd=cmdline.encode()[:511]
    hdr=bytearray(PAGE)
    struct.pack_into('<8s4I', hdr, 0, b'ANDROID!', len(kernel), len(ramdisk), os_version, 1584)
    struct.pack_into('<I', hdr, 40, 4)
    hdr[44:44+len(cmd)]=cmd
    def pad(b): return (len(b)+PAGE-1)//PAGE*PAGE
    body=bytes(hdr)+kernel+b'\x00'*(pad(kernel)-len(kernel))+ramdisk+b'\x00'*(pad(ramdisk)-len(ramdisk))
    open(out,'wb').write(body)
    print('wrote',out,'kernel',len(kernel),'ramdisk',len(ramdisk))
if __name__=='__main__':
    if sys.argv[1]=='pack': pack(open(sys.argv[2],'rb').read(),open(sys.argv[3],'rb').read(),sys.argv[4],sys.argv[5])
    else: print(parse(sys.argv[2]))