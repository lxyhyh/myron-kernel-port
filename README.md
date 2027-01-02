# myron-kernel-port

Redmi K90 Pro Max（代号 myron，SM8850/canoe）的内核工程：把内核基线从当前 6.12 GKI 升级到 Linux 主线 v7.3，并在同一份源码里支持 4KB / 16KB 页面大小。

项目结构是「主线基线 + 分层配置 + 可重放脚本 + 云端 CI」：仓库里只放工程文件（配置、脚本、文档、CI），Linux 源码树和小米厂商源码树由脚本按版本拉取，不提交进 git。

## 当前状态（如实记录）

| 事项 | 状态 |
| --- | --- |
| 基线源码 | ACK android18-7.3-lts（Linux 7.3） |
| 4K / 16K 内核镜像 | CI 构建通过 |
| QEMU 启动冒烟 | 4K 通过；**16K 失败**（late-init 挂住，已记录） |
| 厂商模块 .ko | 227 个（清单见 docs/data/modules-built.md） |
| touch / camera / power / thermal | 全部通过（2/2、2/2、17/17、3/3） |
| display | 2/3（msm_drm 缺厂商私有头） |
| audio | 33/35（wcd_core/wcd9xxx 缺下游 SLIMbus/DSP 头） |
| wlan | 9/10（仅 spi_cnss_proto 缺头） |
| 真机可刷 / 开机 | 未完成 |

> 构建系统性阻塞的证据见 docs/15-build-system-blockers.md。

## 目录

```
configs/     设备实际配置、4K/16K 片段、CI 片段
docs/        事实报告、移植方案、页大小说明、升级手册、参考项目调研
evidence/    从设备抓取的原始证据（cmdline、配置、模块列表）
scripts/     拉源码、拼配置、页大小扫描、升级/冲突报告、设备取证
.github/     GitHub Actions：4K/16K 交叉编译 + 静态审计
```

## 快速开始

```bash
# 1. 拉主线 v7.3 源码（约 1.8G，需磁盘）
bash scripts/fetch-base.sh v7.3

# 2. 拉小米厂商 overlay（浅克隆）
bash scripts/fetch-vendor.sh

# 3. 生成 4K 或 16K 的 .config（只拼配置，不编译）
bash scripts/build-config.sh 16k

# 4. 扫描厂商代码里的 4K 假设，输出报告
python3 scripts/scan-page-size.py trees/myron-w-oss > reports/page-size.md
```

编译只在 GitHub Actions 里跑（见 `.github/workflows/kernel-build.yml`），本地不编译。

## 参考项目

- 本机型 kernel_platform 源码：P8FU-Development/kernel_platform_kernel-6.12_common（ACK 6.12.123）+ lolipuru/android_kernel_xiaomi_sm8850（vendor overlay 3,260 文件）
- 设备树：lolipuru / K90PM-Development / P8FU-Development 的 android_device_xiaomi_myron，均声明 TARGET_OPT_IN_OSS_KERNEL := true
- 升级做法参照：ACK LTS 合并（如 `Merge Android 16 kernel LTS 6.12.123`），不是跨 KMI 跳版本；详见 docs/08-references.md

## 许可

- 本仓库自有的脚本、文档、CI：MIT（见 `LICENSE`）
- 内核补丁与内核配置：GPL-2.0（Linux 衍生）
- 小米/高通厂商代码：按其原许可执行（小米仓库为 GPL-2.0），不改变、不覆盖
- 详细分层见 `NOTICE.md`
