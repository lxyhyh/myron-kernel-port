# 小米厂商 overlay 盘点（myron-w-oss @ eb876f2）

数据来源：`git ls-files` 与 `grep` 统计，可复现（`scripts/vendor-inventory.sh`）。

## 规模

- 文件数：**2401**；工作树 35MB（不含 .git）。
- 语言分布：C 868、头文件 672、Bazel 209、cocci 73、Shell 50、Python 49、Perl 22。

## 目录构成

| 目录 | 文件数 | 说明 |
| --- | --- | --- |
| drivers/ | 1324 | 厂商驱动补丁 |
| scripts/ | 461 | 构建/打包脚本（含 kleaf） |
| include/ | 270 | 内核头文件 |
| net/ | 101 | 网络 |
| kernel/ | 50 | 调度/核心 |
| modules-lists/ | 42 | 各 SoC 模块清单 |
| kleaf-scripts/ | 32 | Bazel 规则 |
| configs/ | 31 | 各平台 .bzl 配置 |
| arch/ | 20 | arm64 架构相关 |
| sound/ | 10 | 音频 |

## drivers 子目录 top

| 子目录 | 文件数 | 备注 |
| --- | --- | --- |
| soc | 234 | Qualcomm SoC 相关最多 |
| xiaomi | 128 | 小米自有驱动 |
| clk | 100 | 时钟树 |
| net | 74 | 网络 |
| hwtracing | 68 | 调试 |
| phy | 63 | 物理层 |
| usb | 48 | USB |
| virt | 40 | 虚拟化 |
| firmware | 36 | 固件加载 |
| thermal | 35 | 温控 |
| interconnect | 32 | 总线互连 |
| iommu | 26 / dma-buf 26 | 内存映射/共享缓冲 |

## 构建依赖链（关键）

```
build.config.msm.myron
  -> . ${ROOT_DIR}/soc-repo/build.config.msm.canoe
       -> soc-repo/build.config.common + build.config.aarch64
```

也就是说，**soc-repo 不在这棵公开树里**：`build_with_bazel.py`、`BUILD.bazel`、`device.bazelrc` 都引用它。没有它，这棵树的驱动无法真正编译。

## KMI

- `files_gki_aarch64.txt`：**7129 行** GKI 符号清单（ROM 的模块接口面）。
- `kmi/*/defconfig/allmodconfig`：3 个（aarch64/arm/x86_64），各 9 行。
- `modules-lists/`：每个 SoC 一份 vendor 模块清单（共 1179 行，最大 68 行）。

## 结论

小米公开的只是「建立在 Qualcomm 内核上的补丁集 + 配置 + 构建脚本」，不是完整内核。7.3 移植必须同时解决 Qualcomm 基座（未公开）与 Android 平台层（7.3 没有），详见 `docs/02-constraints.md`。