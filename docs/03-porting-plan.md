# 移植方案与分阶段计划

## 方案选型（对比过三种）

| 方案 | 优点 | 缺点 | 结论 |
| --- | --- | --- | --- |
| 把厂商树整棵 merge 到 v7.3 | 一次合完，改动集中 | 数万文件冲突、不可审、以后 8.x 更难 | 否 |
| 主线为树干 + 厂商补丁栈（本方案） | 换基线只重放补丁；冲突可量化；8.x 可重复 | 需要维护补丁顺序与依赖 | **采用** |
| 继续 ACK 6.12 + 回移植 | ROM 兼容、可开机 | 内核版本到不了 7.3 | 备选（路线 A） |

## 分层结构

```
第 0 层  ACK android18-7.3-lts（真 Android 公共内核，含 Android 平台层；scripts/fetch-ack.sh 拉取，不提交）
第 1 层  配置层：4K / 16K 两套 config 片段（configs/）
第 2 层  Android 兼容层：binder / dmabuf heaps / vendor hooks（参考 ACK 6.12 移植）
第 3 层  Qualcomm SoC 驱动 + 小米 overlay（对照 kernel_platform 的 common + vendor/xiaomi/sm8850）
第 4 层  modules / devicetrees / boot 产物（对照 sm8850-modules、sm8850-devicetrees）
```

对照线（可构建线）：`scripts/fetch-platform.sh` 可以拉下社区实际使用的 kernel_platform 三件套，用来核对 6.12 基线的构建方式与产物，再决定 7.3 移植的接口边界。

这个结构对 8.x 的意义：换基线时只换第 0 层，第 1~3 层按 `series` 重放，冲突由脚本量化；第 4 层不依赖内核大版本（驱动 API 变化要单独评估）。

## 阶段

### P0 取证与基线（已完成）
设备事实、配置、模块清单、主线 v7.3、overlay 盘点。

### P1 主线构建基线（CI 验证）
用设备实际配置转换出 4K/16K 两套 `.config`，在 GitHub Actions 交叉编译 `Image`。
验收：两条流水线出日志，失败项写进报告；另有 `boot-smoke` 在 QEMU(TCG) 里启动并审计串口日志。
注意：这**只证明主线能被这套配置编译/在虚拟机上启动**，不含任何厂商驱动，也不代表真机能用。

### P2 Android 兼容层
需要的补丁（按优先级）：binder、dma-buf heaps、vendor hooks（`ANDROID_VENDOR_HOOKS`）、`ANDROID_BINDERFS`、ashmem 替代（合并进 mainline 的 `memfd`/dmabuf）、`CONFIG_ANDROID_*` Kconfig。
做法：从 ACK android16-6.12 抽取，逐个移植到 7.3，用 CI 编译验证。

### P3 小米 overlay 分批移植
按依赖从叶子往上：
1. 无 msm 依赖的工具/脚本/配置（先做）。
2. `drivers/xiaomi`（128 文件）。
3. `drivers/soc`（234 文件）里独立的小驱动。
4. clk / interconnect / iommu / dma-buf 等与 Qualcomm 核心强耦合的部分（依赖第 4 层）。
验收：每个补丁单独 `git apply --check` + CI 编译。

### P4 Qualcomm 基座
前置：取得授权源码。没有它，第 3 层里强耦合部分只能停在「待办」。

### P5 模块与 ROM 集成
重编 408 个模块、重新签名、生成 boot/vendor_boot、与 PixelOS/官方 ROM 的 vendor 分区匹配。
这一步必然要真机与编译，超出当前「本地只写代码」的范围。

### P6 16K 全栈
见 `docs/04-page-size.md`。

## 里程碑判定（不粉饰）

- P1 有 CI 日志 = 基线可编译（已完成标准）。
- P2 有补丁且 CI 能过 = Android 层可编译，不代表能开机。
- P3 完成 = overlay 全部重放且 CI 能过，仍不代表能开机。
- 能开机 = 需要 P4/P5 + 真机验证，当前不具备条件。