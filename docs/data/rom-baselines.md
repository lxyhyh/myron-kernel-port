# 两个 ROM 基线（实测数据）

数据来源：`/sdcard/搞机文件/刷机包/` 下的两个 OTA 包，2026-12-31 解包核对。

## 1. 官方包：`myron-ota_full-OS4.0.6.0.XPMCNXM-user-17.0-66564d402b.zip`

| 项 | 值 |
| --- | --- |
| OTA 类型 | AB，payload.bin 10,247,932,511 字节（10.2G） |
| post-build | `<redacted>` |
| incremental | 17OS4.0.261026.213536012.QCPECN.S |
| SDK | 37（Android 17） |
| 安全补丁 | 2026-10-01 |

## 2. 你在用的：`PixelOS_<redacted>.zip`

| 项 | 值 |
| --- | --- |
| OTA 类型 | AB，payload.bin 5,725,587,750 字节（5.7G） |
| post-build | `<redacted>` |
| 安全补丁 | 2026-12-01 |

注意：PixelOS 的 post-build **继承了官方 OS4.0.6.0 指纹**（常见于过 Play Integrity 的伪装），所以手机上 `ro.build.fingerprint` 看起来像官方系统——这不是刷错包。

## 3. 从 PixelOS 解出来的证据

用 `payload-dumper-go 2.1.0` 解 payload：

| 分区 | 大小 | 说明 |
| --- | ---: | --- |
| boot.img | 100,663,296 | Android bootimg（kernel + ramdisk） |
| vendor_boot.img | 100,663,296 | data 格式（vendor ramdisk） |
| vendor_dlkm.img | 137,965,568 | ext4，卷名 vendor_dlkm |
| dtbo.img | 23,068,672 | data 格式 |

关键结论：

1. **PixelOS 的 boot.img 内核 = 官方 stock 内核**：
   `Linux version 6.12.69-android16-6-g43b5ab7e247d-abogki561813157-4k`，kleaf 构建于 2026-09-08，与手机现网 `uname` 完全一致。
   → PixelOS 并没有自己编内核，而是沿用官方 GKI 内核镜像。
2. **vendor_dlkm 里 `modules.dep` 402 条**，与手机 `/vendor/lib/modules` 的 402 个 `.ko` 一致（设备清单 408 行中 6 行是 modules.* 索引文件）。
3. `modules.load` 里混有异平台模块（`camcc-chora`、`camcc-sm4450`、`debugcc-alor` 等），说明原厂模块集本身就有冗余，Route A 精简是有依据的。

## 4. 对兼容基线的意义

- 「符合当前 ROM」的具体含义 = 复现这个内核 + 这套 vendor 模块提供的接口；
- PixelOS 与官方用的是同一内核产物，所以两者对内核的要求 **完全一样**；ROM 名字不影响；
- 回滚 = 刷回官方或 PixelOS 的 boot/vendor_boot（必要时 vendor_dlkm），见 `docs/12-rollback-and-multirom.md`。

## 5. 官方包解包结果与结论（2026-12-31 补充）

| 项 | 官方包 | PixelOS |
| --- | --- | --- |
| boot.img 内核版本 | `6.12.69-android16-6-g43b5ab7e247d-abogki561813157-4k` | **完全相同** |
| boot.img md5 | 75aed2bc… | 5273184c…（不同，但内核串一致） |
| vendor_boot.img | 100,663,296 | 100,663,296（内容不同） |
| dtbo.img | 23,068,672 | 23,068,672（内容不同） |
| vendor_dlkm 格式/大小 | erofs / 59,326,464 | ext4 / 137,965,568 |
| vendor_dlkm 模块数（modules.dep） | **402** | **402** |

模块名逐个对比：**官方与 PixelOS 的 402 个模块名完全一致**；
抽样二进制比对：`zram.ko`、`aw882xx_dlkm.ko` 的 md5 **完全相同**。

结论：

- PixelOS = 官方 stock 内核 + 官方 stock 模块，只换了 system/product 层；
- 两者对内核的要求完全等价，兼容基线可以只写一套；
- 换 7.3 内核必须同时提供 7.3 编的 `vendor_dlkm`（内核与模块必须成对），否则原厂 402 个 6.12 模块全部加载失败；
- 解包产物在 `out/official/`、`out/pixelos/`（gitignore），复现见 `scripts/rom-baseline.sh`。
