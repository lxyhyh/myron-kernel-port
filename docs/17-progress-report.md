# myron 内核 7.3 移植报告（阶段性）

更新时间：2027-01-02

## 1. 目标

把 Redmi K90 Pro Max（myron，SM8850/canoe，出厂 6.12 GKI）升级到 Linux 7.3，保留小米/高通驱动，同一源码支持 4KB/16KB 页，并产出可刷镜像与完整移植记录。

## 2. 内核基线

- 基线：ACK android18-7.3-lts（Linux 7.3，含 Android 平台层）；
- 设备实测：SM8850 / canoe / Android 17 / 6.12.69-android16-6 / 4K 页；
- CI：`kernel-build` 4K、16K 均成功；`boot-smoke` 4K 通过，**16K 当前失败**（内核在 late-init 阶段挂住，日志行数 600–900s 不再增长，非 SMP/initramfs 问题，待查）。

## 3. 可刷镜像

- 自研无依赖 boot.img v4 打包器（`scripts/bootimg.py`），与官方 boot.img 头字段对齐（header_version=4、header_size=1584、4096 对齐）；
- CI 实际产出 `boot-4k.img`（kernel 43,454,976 + ramdisk 277,991，sha256 已记录）；
- 刷机与回滚步骤见 `docs/16-flash-guide.md`；未做 AVB 签名。

## 4. 厂商模块

- 以设备 402 个 `.ko` 为契约建立映射：335 个有源码、54 个无源码、13 个对象缺失（`docs/data/module-build-map.csv`）；
- 已产出 `.ko`：200+ 个（实时清单 `docs/data/modules-built.md`）；
- 已完成子系统：touch 2/2、camera 2/2；
- audio 33/35、display 2/3、wlan 4/10、security 3/5、modem 8/26 等仍在推进。

## 5. 构建方法

- manifest 模式：按模块名从厂商树取源码，扁平 stage + 7.3 适配 fixup + 外部 `M=` 编译；
- in-tree 模式：厂商树原样放进 ACK，用厂商 Makefile/Kbuild 构建（用于目录级 obj-y 的树）；
- 统一适配层：`scripts/vendor-manifest-compat.h`、`vendor-manifest-fixups.py`、`fixup-tree.py`。

## 6. 系统性阻塞（证据见 docs/15-build-system-blockers.md）

- wlan 的 qca-wifi-host-cmn/qdf 等依赖 Android 构建变量；
- display 的 msm_drm 缺 `hfi_interface.h`；
- audio 的 wcd_core/wcd9xxx 缺下游 SLIMbus element API 与 `wcd-dsp-mgr.h`；
- dataipa 头链未完全打通。

## 7. 未完成与风险

- 真机刷入/开机未验证（需要用户操作，且当前模块不完整）；
- 200+ `.ko` 仅证明“编译产出”，未验证 vermagic/签名/加载顺序；
- boot.img 未签名；16K 版本需整机配套。

## 8. 验证方法

- 内核：`kernel-build.yml`、`boot-smoke.yml`；
- 模块：`vendor-intree.yml`（manifest/in-tree 两种模式，逐模块日志随 artifact 上传）。