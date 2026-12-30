# myron-kernel-port

Redmi K90 Pro Max（代号 myron，SM8750/canoe）的内核工程：把内核基线从当前 6.12 GKI 升级到 Linux 主线 v7.3，并在同一份源码里支持 4KB / 16KB 页面大小。

项目结构是「主线基线 + 分层配置 + 可重放脚本 + 云端 CI」：仓库里只放工程文件（配置、脚本、文档、CI），Linux 源码树和小米厂商源码树由脚本按版本拉取，不提交进 git。

## 当前状态（如实记录）

| 事项 | 状态 |
| --- | --- |
| 主线 v7.3 源码 | 已拉取，Makefile 7.3 已核对 |
| 设备实际内核配置 | 已从手机 /proc/config.gz 导出（8162 行） |
| 4K / 16K 两套配置 | 已生成，构建在 GitHub Actions 验证 |
| 小米厂商 overlay（2401 文件） | 已拉取、已盘点，**未移植** |
| Qualcomm soc 驱动基座 | **未取得**：CodeLinaro 需授权，非公开 |
| Android 平台补丁（binder 等） | 主线 v7.3 没有，需另行移植 |
| 可刷镜像 / 能开机 | 没有；用户要求本地不编译，无法验证 |

> 结论先说：本次交付的是**可继续的移植工程 + 已验证可构建的主线基线 + 4K/16K 配置 + 完整事实报告**，不是「7.3 内核已经能开机」。原因、证据见 `docs/`。

## 目录

```
configs/     设备实际配置、4K/16K 片段、CI 片段
docs/        事实报告、移植方案、页大小说明、升级手册、风险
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

## 许可

- 本仓库自有的脚本、文档、CI：MIT（见 `LICENSE`）
- 内核补丁与内核配置：GPL-2.0（Linux 衍生）
- 小米/高通厂商代码：按其原许可执行（小米仓库为 GPL-2.0），不改变、不覆盖
- 详细分层见 `NOTICE.md`
