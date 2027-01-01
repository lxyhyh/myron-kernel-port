# 设备与系统事实（含原始证据）

所有数据来自 2026-12-31 通过 Shizuku adb shell（uid 2000）读取，原始文件在 `evidence/`。

## 设备

| 项 | 值 |
| --- | --- |
| 型号 | Redmi 25102RK69C（Redmi K90 Pro Max） |
| 代号 | myron |
| SoC 平台 | Qualcomm SM8850（平台代号 canoe；手机实测 ro.soc.model=SM8850、ro.board.platform=canoe） |
| Android | 17（SDK 37） |
| 运行内核 | `6.12.69-android16-6-g43b5ab7e247d-abogki561813157-4k` |
| 页大小 | 4096（`getconf PAGESIZE`） |
| /data 文件系统 | f2fs，4K 块 |
| 内核模块数 | 408（/vendor/lib/modules） |

## 系统身份（注意：两个指纹不一致）

```
ro.build.fingerprint <redacted>
ro.system.build.fingerprint <redacted>
ro.vendor.build.fingerprint <redacted>
/proc/cmdline               swinfo.fingerprint=<redacted>
```

- `ro.build.fingerprint` 是**官方澎湃 OS 4.0.6.0 XPMCNXM** 的指纹。
- 但 cmdline 里的 `swinfo.fingerprint` / `mtdoops.fingerprint` / `bootmonitor.fingerprint` 是 `<redacted>`，与刷机包目录里的 `PixelOS_<redacted>.zip` 完全同名。
- **推断（非事实）**：系统是 PixelOS 17.0 20261225，但 build.prop 指纹沿用了官方值（常见于通过 Play Integrity 的指纹伪装或 ROM 保留了 stock 指纹）。需要用户确认；若实际是官方系统，约束部分按官方 ROM 执行。

## 内核配置要点（来自 /proc/config.gz，完整 8162 行在 configs/）

```
CONFIG_LOCALVERSION="-4k"
CONFIG_ARM64_4K_PAGES=y
# CONFIG_ARM64_16K_PAGES is not set
CONFIG_ARM64_VA_BITS=39
CONFIG_MODVERSIONS=y
CONFIG_MODULE_SIG=y / CONFIG_MODULE_SIG_ALL=y
CONFIG_MODULE_SIG_PROTECT=y / CONFIG_MODULE_SIG_PROTECT_LIST="protected_module_names_list"
```

含义：当前内核 = 4K 页 + 39 位 VA + 模块签名与版本校验。408 个预编译模块和内核是同一次构建的产物，换内核必须一起换。

## 启动参数里值得注意的（完整见 evidence/device-cmdline.txt）

- `android_arch_task_struct_size=1024`、`kasan=off`、`pcie_ports=compat` 等 Android/GKI 常用参数。
- `bootconfig` 出现两次，说明 build config 被拼接。

## 证据文件

| 文件 | 内容 |
| --- | --- |
| evidence/device-getprop.txt | 全部 getprop |
| evidence/device-cmdline.txt | /proc/cmdline |
| evidence/device-uname.txt | uname -a |
| evidence/device-modules.txt | /vendor/lib/modules 列表（408 行） |
| configs/myron-6.12-stock.4k.config | /proc/config.gz 解压结果 |
