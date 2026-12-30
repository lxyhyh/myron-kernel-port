# 硬约束：为什么「7.3 + 符合当前 ROM」不能只靠改代码实现

这一页只写有证据的约束，不写愿望。原文引用的探测命令与结果都能复现。

## 1. GKI / KMI：408 个预编译模块和内核是绑死的

- 设备内核配置：`CONFIG_MODVERSIONS=y`、`CONFIG_MODULE_SIG=y`、`CONFIG_MODULE_SIG_PROTECT_LIST="protected_module_names_list"`。
- `/vendor/lib/modules` 有 408 个 `.ko`，全部由厂商用同一棵 6.12 内核构建、签名，并有受保护模块清单。
- KMI（内核模块接口）不是 Linux 主线的 ABI：它是 Android GKI 冻结的符号集（小米 overlay 里 `files_gki_aarch64.txt` 有 7129 行符号清单）。
- **换到 v7.3 主线后，这些模块的版本校验、符号引用、签名链全部对不上**，必须用完整厂商源码重编全部 408 个模块。

## 2. Android 平台补丁不在主线里

- binder、dma-buf heaps、vendor hooks、`CONFIG_ANDROID_*` 等只在 ACK（android16-6.12 / android17-6.18）上维护；Linux v7.3 主线没有。
- 事实核对：`aosp-mirror/kernel_common` 的 `android-mainline` 分支在 2026-12 仍是 **6.18-rc6**；Android 的平台主线没有跟到 7.x。
- 结论：v7.3 内核要跑 Android 用户态，需要把 Android 补丁栈整体移植（Google 自己在 android-mainline 分支做这件事，但基线是 6.18 不是 7.3）。

## 3. Qualcomm 驱动基座不是公开源码

- 小米 `build.config.msm.myron` 第一行：`. ${ROOT_DIR}/soc-repo/build.config.msm.canoe`。
- 也就是：Xiaomi 仓库只提供 **2401 文件的 overlay**（驱动补丁、配置、kleaf 脚本），真正的 SoC 驱动基座在 `soc-repo`（Qualcomm msm-6.12 / kernel_platform）。
- 探测结果：`git ls-remote https://git.codelinaro.org/clo/la/kernel/msm-6.12` → `could not read Username`，**需要授权账号，公开不可得**。

## 4. 小米只公开 overlay，完整源码由社区按 kernel_platform 维护

- 小米公开仓库 `MiCode/Xiaomi_Kernel_OpenSource` 的 `myron-w-oss` 分支：2401 文件 / 35MB，是建立在 Qualcomm `soc-repo` 上的 overlay。
- **完整源码不是没有**：社区按 Qualcomm `kernel_platform` 结构维护了可以构建的整套源码（ACK 公共树 + vendor overlay + modules + devicetrees），见 `docs/08-references.md`。ROM 设备树里的 `TARGET_OPT_IN_OSS_KERNEL := true` 就是证据。
- 所以真正的约束不是「没有源码」，而是：这些社区树都锚在 ACK **6.12**，且与具体 ROM 的模块/分区产物绑定。

## 5. 16K 页同样被预编译模块卡住

- 16K 内核不能加载 4K 构建的 `.ko`（代码里对页大小的假设、对齐、偏移都不同），也不能直接用部分厂商 HAL 与二进制。
- 所以「支持 16K」在这台机器上同样依赖**全量厂商源码重编**，不是只改 `CONFIG_ARM64_16K_PAGES`。

## 5. 小米开源的内核源码本身不完整

用户已明确指出这一点，证据也吻合：

- 小米公开的 `myron-w-oss` 只有 2401 个文件，是叠加在 Qualcomm `soc-repo` 之上的 overlay；`build.config.msm.myron` 第一行就依赖 `soc-repo/build.config.msm.canoe`。
- 单独拿这份源码编译，缺驱动/缺配置/缺模块，**不可能正常启动**。
- 社区能构建的版本用的是 kernel_platform 全套（ACK common + vendor/xiaomi/sm8850 + modules + devicetrees + prebuilts），见 `docs/08-references.md`；即便如此也只在对应 ROM 里验证过。

因此本仓库从不把「编译小米公开部分」当成可启动的证明，CI 里编的始终是主线 v7.3 + 配置转换，不是设备内核。

## 由约束推出的两条路

| 路线 | 做法 | 代价 |
| --- | --- | --- |
| A. ROM 兼容优先 | 继续用 ACK 6.12（GKI）基线，只回移植 7.3 的子系统改进 + 4K/16K 配置研究 | 内核版本号到不了 7.3 |
| B. 主线优先 | 以 v7.3 为主线，重做 Android 平台层与全部驱动（postmarketOS 路线） | 放弃「符合当前 ROM」；本工程按此路线推进 |

用户已选择 B，并要求保留小米/高通驱动。本仓库的定位是把 B 做成「可继续的工程」，并把 A 当作对照方案记录在 `docs/03-porting-plan.md`。
