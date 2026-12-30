# 验证记录：哪些验证过，哪些没有

用户要求本地不编译、不测试，所以本仓库的验证分成三类：本地静态验证（已做）、CI 云端验证（已配置，运行状态见下）、真机验证（未做，也不在本阶段范围）。

## 一、本地已做的静态验证（2026-12-31）

| 验证 | 命令 | 结果 |
| --- | --- | --- |
| 4K 配置合并 | `bash scripts/build-config.sh 4k` | 生成 `out/config-4k.config`，6508 项 |
| 16K 配置合并 | `bash scripts/build-config.sh 16k` | 生成 `out/config-16k.config`，16K=y、4K=n、VA_BITS_48=y |
| 补丁可应用 | `bash scripts/apply-series.sh --check` | 1/1 可应用，0 失败 |
| 页大小扫描 | `python3 scripts/scan-page-size.py trees/myron-w-oss` | 1304 处命中 / 202 文件，其中硬编码 4096 共 59 处 |
| 厂商盘点 | `bash scripts/vendor-inventory.sh` | 2401 文件，与 docs/07 数字一致 |
| 升级报告 | `bash scripts/upgrade-report.sh v7.3` | 输出补丁可用性与冲突表 |
| 启动日志审计 | `bash scripts/audit-boot-log.sh`（好/坏样例） | 好样例 PASS，panic 样例 FAIL |
| 脚本语法 | `bash -n`、`python3 -m py_compile`、YAML 解析 | 全部通过 |

## 二、CI 云端验证（已配置）

| 工作流 | 内容 | 状态 |
| --- | --- | --- |
| kernel-build | 4K/16K 两套配置交叉编译 `Image` | 已触发，排队中（GitHub 托管 runner 未分配） |
| boot-smoke | 编译后在 QEMU(TCG) 启动，串口出现 BOOT_TEST_OK 且无 panic 才通过 | 已触发，排队中 |
| static-audit | 页大小扫描、厂商盘点、补丁可应用性 | 已触发，排队中 |

> **原因已查明（2026-12-31 05:55 补记）**：不是工作流配置问题，也不是 GitHub 自动取消，而是 GitHub 官方故障：
>
> - 状态页 `githubstatus.com`：整体 `Partially Degraded Service`，Actions `degraded_performance`；
> - 故障事件 **"Run start delays for Actions runners"**，开始时间 `2026-12-30T20:05:27Z`，最后更新 `21:27:37Z`："We have identified a cause for the delayed GitHub Actions runner assignments and we are rolling out a mitigation."
> - 我们的运行在 21:15~21:56Z 创建，全部落在故障窗口内，runner 分配被积压；同一账号其他仓库 12-29 的 Actions 正常运行，证明账号与仓库设置无问题；job 的 `labels` 为 `ubuntu-24.04`，与官方镜像标签一致；`runner_name` 为空 = 没分到 runner。
> - 页面上显示的 `cancelled` 是本人用 `gh run cancel` 主动取消排队任务（避免重复占队列），不是 GitHub 自动取消。

**处理**：保留一次手动触发的排队运行，等 GitHub 故障恢复后观察它是否开始执行；不要在故障期间连点。

## 三、未做（明确边界）

- 真机刷入与开机验证：需要编译产物 + 完整厂商源码 + 真机，当前均不具备。
- 408 个厂商模块的 16K 重编：需要完整 kernel_platform 构建环境。
- 7.3 上 Android 用户态验证：Android 平台层尚未移植。

## 四、复现方式

```bash
bash scripts/build-config.sh 16k
bash scripts/apply-series.sh --check
python3 scripts/scan-page-size.py
```

云端：仓库 Actions 页面点 `Run workflow`。