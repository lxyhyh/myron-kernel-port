# 构建系统性阻塞（事实记录）

以下模块无法用当前 manifest/in-tree 两种方式产出 `.ko`，原因不是 7.3 API，而是**厂商构建系统依赖缺失**：

## 1. wlan（qcacld / qca-wifi-host-cmn）

- in-tree 模式（vendor Makefile 原样）在 `qca-wifi-host-cmn/qdf`、`spectral/qca_spectral` 等目录报 `No rule to make target`；
- 这些目录的对象列表由厂商 Makefile 变量在 Android 构建环境（`MODULE_DRM_MSM`、`KERNEL_BUILD`、defconfig 片段）下才展开，Kbuild 无法独立复现；
- **更新（round 55）**：wlan 已到 7/10——`cnss2`、`icnss2`、`cnss_nl`、`cnss_prealloc`、`cnss_utils`、`radio-i2c-rtc6226-qca`、`wlan_firmware_service` 均产出 `.ko`；剩余 `cnss_plat_ipc_qmi_svc`（重复定义）、`rmnet_wlan`（`ipv6_stub` 已从 7.3 移除）、`spi_cnss_proto`（缺 `spi_stub_driver.h`，仓库内不存在）。

## 2. display（techpack display-drivers）

- `msm_drm` 依赖 `hfi/hfi_interface.h`，该头在所有已拉取树中不存在；
- 其余 2 个 display 模块（drm_display_helper、msm_ext_display）已产出 `.ko`。

## 3. audio 两个 wcd 模块

- `wcd_core_dlkm` 需要厂商 SLIMbus element API（`struct slim_ele_access`、`slim_request_val_element` 等），四套树的 `include/linux/slimbus.h` 都不含这些符号；
- `wcd9xxx_dlkm` 需要 `sound/wcd-dsp-mgr.h`，树里只有 `wcd-dsp-mgr.c`，没有头文件；
- 其余 33 个 audio 模块已产出 `.ko`。

## 4. dataipa

- `ipa.h` 已可定位，但 `ipa_wdi3.h` 等厂商头存在 stub 语法问题（已加统一修复）；
- 更深层依赖 `ipa` 设备的平台配置，尚未验证到链接阶段。

## 结论

这些目录属于“只能用厂商 Android/kernel_platform 构建环境产出”的部分。要完成它们，需要：

1. 补齐厂商缺失头（Qualcomm msm-6.12 下游树）；
2. 或在 ACK 树里复现厂商 defconfig/bzl 的完整 CONFIG 组合；
3. 或改用 kernel_platform 的原生 kleaf/bazel 构建（需要完整 vendor 树，不在公开仓库范围内）。

已产出的 `.ko` 清单见 `docs/data/modules-built.md`。