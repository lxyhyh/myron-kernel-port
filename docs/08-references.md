# 参考项目调研：别人怎么升级基线、这台机器的源码长什么样

调研时间 2026-12-31，全部来自公开仓库（GitHub API / 文件内容），链接可点。

## 一、这台设备的完整内核源码其实存在，但不在小米仓库里

LineageOS / EvolutionX / Infinity-X 的 myron 设备树都写了同一行：

```make
TARGET_OPT_IN_OSS_KERNEL := true
```

意思是 ROM 用 **OSS 内核源码**构建，而不是用预编译内核。对应的源码是 Qualcomm `kernel_platform` 结构，以 [P8FU-Development/local_manifests/myron.xml](https://github.com/P8FU-Development/local_manifests) 为例，内核相关项目：

| 路径 | 仓库 | 分支（示例） |
| --- | --- | --- |
| kernel-6.12/common | P8FU-Development/kernel_platform_kernel-6.12_common | myron-ksu-next |
| .../vendor/xiaomi/sm8850 | android_kernel_xiaomi_sm8850 | lineage-24.0 / 24.2 |
| .../vendor/xiaomi/sm8850-modules | android_kernel_xiaomi_sm8850-modules | lineage-24.0 |
| .../vendor/xiaomi/sm8850-devicetrees | android_kernel_xiaomi_sm8850-devicetrees | lineage-24.0 |
| kernel-6.12/build/kernel | kernel/build | main-kernel-2025 |

外加 prebuilts（clang、build-tools、rust、ndk-r26）等共 20+ 个项目。

也就是说：**小米只公开了 vendor overlay（2401 文件），ACK 公共树 + 高通驱动 + 模块 + 设备树由社区维护并公开**。这是本工程之前漏掉的关键事实。

## 二、这些项目是怎么「升级基线」的

### 1. 同 KMI 内的 LTS 升级（主流做法）

[P8FU-Development/kernel_platform_kernel-6.12_common](https://github.com/P8FU-Development/kernel_platform_kernel-6.12_common) 的提交能直接看到做法：

```
2bad3ea5 2026-12-23 Merge Android 16 kernel LTS 6.12.123
c3107f4a 2026-12-22 Merge 6.12.123 into android16-6.12-lts
31022e15 2026-12-22 Merge 5e05338734c4 (...) into android16-6.12-lts
```

即：把 Google ACK 的 `android16-6.12-lts` 分支持续合进厂商/社区树，**基线始终是 6.12，靠 LTS 小版本前进**。这样 KMI 不破，408 个模块与 ROM 才能继续匹配。

### 2. 功能叠加而不是换基线

[K90PM-Development/android_kernel_common](https://github.com/K90PM-Development/android_kernel_common)（分支 android16-6.12-bakasu）在同一 6.12 上叠加：BakaSU、SUSFS、BORE、ADIOS、BBRv3、NTSync、Re:Kernel 等（提交里能看到 `drivers/rekernel`、`fs/susfs`）。这也是国内改机圈常见做法。

### 3. 主线式移植（与本工程目标最接近的先例）

- Google [android-mainline](https://github.com/aosp-mirror/kernel_common)：把 mainline 持续合进 Android 平台树。2026-12-31 核对仍是 **6.18-rc6**，说明 Android 平台层还没跟到 7.x。
- [msm8998-mainline/linux](https://github.com/msm8998-mainline/linux)：老设备的「主线 + 补丁栈」路线，放弃 Android 兼容，证明这条路可行但工作量大。

### 4. Qualcomm 官方的 ACK→SoC 合并工具

vendor overlay 里自带 `ack2soc.sh` + `ack2soc/`（Qualcomm 版权），专门把 ACK 的改动按子系统/团队导入 SoC 树，并生成「缺失改动」「停滞驱动」报告。这正好是我们 7.3 移植需要的工具形态：**批量差异 + 报告**，而不是手工 rebase。

## 三、本机型的第三方设备树（可直接参考）

| 仓库 | 用途 |
| --- | --- |
| [lolipuru/android_device_xiaomi_myron](https://github.com/lolipuru/android_device_xiaomi_myron) | LineageOS 风格设备树，OSS kernel |
| [K90PM-Development/android_device_xiaomi_myron](https://github.com/K90PM-Development/android_device_xiaomi_myron) | EvolutionX 设备树（上游另有 -os3 版本） |
| [P8FU-Development/android_device_xiaomi_myron](https://github.com/P8FU-Development/android_device_xiaomi_myron) | Infinity-X 设备树 + 完整 manifest |
| [haohao3001/OrangeFox-REDMI-K90ProMax-myron](https://github.com/haohao3001/OrangeFox-REDMI-K90ProMax-myron) | OrangeFox Recovery 设备树 |
| [MissMyTime/twrp_device_sm8850](https://github.com/MissMyTime/twrp_device_sm8850) | SM8850/canoe 系列 TWRP 设备树与源码补丁 |
| [P8FU-Development/kernel_platform_kernel-6.12_common](https://github.com/P8FU-Development/kernel_platform_kernel-6.12_common) | 实际用于构建的 ACK 公共树 |
| [lolipuru/android_kernel_xiaomi_sm8850](https://github.com/lolipuru/android_kernel_xiaomi_sm8850) | vendor/xiaomi/sm8850 overlay（3260 文件） |

## 四、调研结论（修正本工程的判断）

1. 「完整内核源码不可得」是错的：ACK 公共树 + Qualcomm 驱动 + 模块 + 设备树由社区公开维护；缺的只是与具体 ROM 完全一致的构建产物。
2. 现实中的基线升级 = **ACK LTS 小版本前进**（6.12.69 → 6.12.123），不是跨 KMI 换 7.3。所有在维护的项目都这么做，且都有提交记录可查。
3. 要 7.3 又要「符合 ROM 要求」，代价是自建 Android 平台层（等价于把 android-mainline 的工作从 6.18 搬到 7.3），没有公开先例可抄。
4. 因此本工程后续按两条线走：
   - **主线线**：v7.3 基线的构建与移植研究（当前 CI 在验证）；
   - **可构建线**：用 kernel_platform 三件套（common + vendor overlay + modules/devicetrees）复现设备内核构建，作为对照与回退。

## 五、待办修正

- [ ] 用 P8FU common（myron-ksu-next）+ lolipuru vendor overlay 复现 6.12 基线构建（CI 需要 Bazel 与 prebuilts，成本高，先评估）。
- [ ] 把 ack2soc 的「差异报告」思路做成 7.3 移植脚本（`scripts/upgrade-report.sh` 已有雏形）。
- [ ] 对照设备树的 boot/vendor_boot 配置，确认 7.3 移植后镜像布局不变。

## 六、实测：拉下来之后的真实数字（2026-12-31）

| 源码 | 版本/分支 | 文件数 | 体积 |
| --- | --- | --- | --- |
| kernel/platform/common（P8FU） | 6.12.123 / myron-ksu-next | 87,553 | 1.9G |
| vendor/xiaomi/sm8850（lolipuru） | lineage-24.2 | 3,260（其中 1,189 与 common 路径重合） | 61M |
| Linux 主线（torvalds） | v7.3 | 96,068 | 1.8G |

mainline 与 ACK 6.12.123 的路径差异（只比文件名，不比内容）：

- ACK 独有 **5,071** 个文件：drivers 1,596、Documentation 839、arch 714、tools 589、fs 357、include 340……
- 主线独有 **13,586** 个文件：drivers 4,406、tools 2,447、Documentation 2,123、arch 1,889、include 709、rust 466……
- 两边都有 82,482 个文件。

含义：7.3 移植不是「搬 5 千个文件」，而是要在 1.3 万个上游新文件、5 千个 Android/高通文件之间重新对齐 API——这就是为什么参考项目都选择在 6.12 LTS 内前进。

## 七、对原计划的修正

1. vendor 基线从「小米 2401 文件 overlay」改为 **kernel_platform 三件套**（common + vendor/xiaomi/sm8850 + modules/devicetrees）。
2. 升级手法的直接参照物是 P8FU common 的 LTS 合并提交，而不是 torvalds 主线 tag。
3. 7.3 仍是目标，但把它定义为「在研究分支上推进」：先复现 6.12 可构建基线（对照线），再逐层把 API 对齐到 7.3。
