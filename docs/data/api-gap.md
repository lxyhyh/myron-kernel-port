# 升级前 API 缺口预检（不依赖编译）

方法：从官方 `vendor_dlkm` 的 402 个 `.ko` 提取未定义符号（厂商模块需要的内核 API），再对比 ACK 6.12 与 ACK 7.3 的 `EXPORT_SYMBOL*`。

## 数字

- 厂商模块需要的内核符号：**4,546** 个；
- ACK 7.3 仍以原名导出：3,437；
- 6.12 有、7.3 不再原名导出：**109 个**，其中：
  - 19 个是宏/改名（源码编译自动适配，如 `alloc_workqueue_noprof`、`mutex_init_generic`、`debugfs_create_file_*`、`snd_soc_register_component_*`）；
  - 90 个需要逐个核实（见 `out/api-gap-classified.json`，仓库外）。

## 需要重点处理的真实 API 变更（按子系统）

| 子系统 | 变更 | 影响 |
| --- | --- | --- |
| dma-fence | `fence->lock` 移除、`dma_fence_array_create` 去参、`enable_sw_signaling` 改名、`signal*` 返回 void | synx/display/相机/视频 |
| timer | `init_timer_key` 改名 `timer_init_key`（宏） | 全厂 |
| debugfs | `debugfs_create_file` 变为宏，新增 `_short/_size/_unsafe` | 全厂 |
| GPIO | `devm_gpio_request` 移除，改用 `devm_gpio_request_one` | touch/传感器 |
| workqueue | `alloc_workqueue` 宏化（`_noprof`） | 全厂 |
| sound | `snd_soc_register_component` 宏化、`snd_soc_dapm_kcontrol_*` 变更 | audio |
| crypto | `crypto_shash_update/final` 不再导出（源码仍可调） | securemsm |
| iommu | `iommu_domain_alloc` 需传 bus | 相机/显示 |
| page | `page_pinner_*` 移除 | 显示/相机 |
| net | `skb_add_rx_frag_netmem`、`napi_gro_*` 变更 | wlan/dataipa |

## 结论

- 这些缺口**不需要靠 CI 一次次试**：符号级差异已经量化，可按子系统批量修；
- CI 只用来确认批量修完的结果，不再承担“发现问题”的职责；
- synx 已经编译+链接通过，卡在 modpost 缺内核 `Module.symvers`，已改为复用 `kernel-build` 产物的符号表。
## 预扫描：厂商模块里的已移除/变化 API 计数

| 模块 | 命中 |
| --- | --- |
| audio-kernel | ASoC 宏化 32、debugfs 67（debugfs 为宏，源码兼容） |
| display-drivers | dma-fence array 1、debugfs 96 |
| camera-kernel | strncpy 11、debugfs 66 |
| graphics-kernel | iommu 9（已是新签名）、dma-fence array 1 |
| wlan | NAPI 1、debugfs 50 |
| touch-drivers | strncpy 26、devm_gpio_request 2、debugfs 22 |
| synx-kernel | dma-fence lock 9、array 4、旧名 4 |

已加入 `scripts/vendor-fixups/common.py` 的批量修补：`strncpy→strscpy`、`devm_gpio_request→devm_gpio_request_one(..., GPIOF_IN, ...)`、dma-fence 家族。

## synx-kernel 结论

源码编译通过（所有 `CC [M]`、`LD [M] synx-driver.o` 成功）；modpost 因外部模块缺内核符号表未产出 `.ko`，需入树构建，已在预检报告记录。
## 进度快照（2026-12-31 20:40）

- synx-kernel：源码编译通过；
- touch-drivers：源码编译通过（预修补后一次通过）；
- display-drivers：核心 24 个文件（msm core + mi_disp）编译通过；
- display 的 sde/dsi/dp 需要显式打开 `CONFIG_DRM_MSM_SDE/DSI/DP` 才参与编译，正在验证。
## display 适配新增映射（7.3）

| 6.12 | 7.3 |
| --- | --- |
| `drm_bridge_funcs.pre_enable/enable/disable/post_disable` | `atomic_pre_enable/atomic_enable/atomic_disable/atomic_post_disable`（参数 `struct drm_atomic_commit *`） |
| `drm_bridge_funcs.attach(bridge, flags)` | `attach(bridge, encoder, flags)` |
| `drm_panel_init()`（内核导出） | 内核改 static；模块内自实现等价初始化 |
| `clk_ops.round_rate` | 移除；生成 `determine_rate` 适配（调用原 round_rate） |
| `vb2_ops.wait_prepare/wait_finish` | 移除 |
| `struct drm_device.struct_mutex` | 移除（锁语义需真机验证） |
| `pfn_t` / `__pfn_to_pfn_t` | 移除；`vmf_insert_mixed(vma, addr, pfn)` |

## display-drivers 结果

2026-12-31 16:09（run 52996276598）：**源码编译通过**（SDE/DSI/DP/rotator/HFI/mi_disp 全量，167+ 文件，modpost 缺符号表未产出 .ko）。
## 厂商模块编译进度（2026-12-31 16:30）

| 模块 | 结果 | 备注 |
| --- | --- | --- |
| display-drivers | ✅ 源码编译通过 | 167+ 文件，run 52996276598 |
| video-driver | ✅ 源码编译通过 | run 52997770328 |
| camera-kernel | ✅ 源码编译通过 | run 52999191143 |
| synx-kernel | ✅ 源码编译通过 | |
| touch-drivers | ✅ 源码编译通过 | |
| graphics-kernel | 收敛中 | fence_value_str / KGSL 配置已处理 |
| audio-kernel | ⛔ 结构性阻塞 | 顶层 Kbuild 为目录级 obj-y，外部构建不展开 |
| dataipa | ⛔ 结构性阻塞 | Makefile 仅 obj-$(CONFIG_ARCH_QCOM) += drivers/platform/msm/ |
| wlan / eva / securemsm | 探针中 | |
