# 回滚、多 ROM 与模块四档策略

> 回答三个问题：为什么需要基线、为什么不能乱丢模块、刷回 HyperOS 怎么办。

## 1. 「基线」不是锁死，是版本化对照

- 每个 ROM 版本（官方 OS4.0.6.0、PixelOS 20261225、以后的新版）各记一条：指纹、安全补丁、内核版本、`vendor_dlkm` 模块清单。
- 内核工程共用一棵树，按基线生成不同变体（config / DT / modules.load）。
- 新 ROM 出来时，只加一条基线，旧的不删。

## 2. 模块四档（替代「直接丢」）

| 档位 | 例子 | 处理 |
| --- | --- | --- |
| 必需 | UFS、USB、SMMU、电源、显示、触控 | 必须移植并默认加载 |
| 可选 | 相机、视频、Wi-Fi 变体、部分传感器 | 编出来，不默认 load，需要时 `insmod` |
| 调试 | `dump_binder`、`dump_display`、`gpu_*_stats`、`hypsys_netlink` | 保留编译，专供功能测试/对比 |
| 不移植 | 确认异平台/无硬件（如 chora/sm4450 的 camcc） | 源码保留、不动、不加载 |

**原厂 `.ko` 永远备份，不删。**

## 3. 刷回 HyperOS / PixelOS 的步骤

前提：只改 boot / vendor_boot（必要时 vendor_dlkm），不动 `/vendor`、`/odm`、用户数据。

### 备份（刷之前做一次）

```bash
adb shell su -c 'dd if=/dev/block/by-name/boot of=/sdcard/backup-boot.img'
adb shell su -c 'dd if=/dev/block/by-name/vendor_boot of=/sdcard/backup-vendor_boot.img'
adb shell su -c 'dd if=/dev/block/by-name/dtbo of=/sdcard/backup-dtbo.img'
adb shell su -c 'dd if=/dev/block/by-name/vendor_dlkm of=/sdcard/backup-vendor_dlkm.img'
```

或者直接用解包出来的镜像（`out/pixelos/*.img`）当恢复包。

### 回滚

```bash
fastboot flash boot        <官方或 PixelOS 的 boot.img>
fastboot flash vendor_boot <对应 vendor_boot.img>
fastboot flash dtbo        <对应 dtbo.img>
# 如果动过 vendor_dlkm：
fastboot flash vendor_dlkm <对应 vendor_dlkm.img>
```

最稳妥的测试方式：**先 `fastboot boot boot.img` 临时启动**，能进系统再考虑 `flash`。

### 官方整包兜底

`myron-ota_full-OS4.0.6.0...zip` 与 `PixelOS_...zip` 都是 AB 全量包，可用官方工具/第三方 OTA sideload 整体恢复。

## 4. 功能验证怎么做

1. 先记 stock（6.12）基线：每个子系统的状态、`/dev` 节点、日志；
2. 再启动 7.3：跑同一张检查表，逐项打勾；
3. 调试模块在两边都加载，输出才能对比；
4. 结果写进 `docs/data/feature-matrix.md`（待建）。

## 5. 安全提醒

- 非安全侧没有硬件 watchdog：改 config/首次启动时人要在设备旁，必要时长按电源 10 秒；
- 没验证前不要 `fastboot flash`；
- 动 vbmeta/verified boot 前先确认设备状态，别把自己锁在 bootloader 外面。
