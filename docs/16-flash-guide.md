# 刷机说明（boot.img 预览版）

> 状态：这是**内核预览版**刷机流程，不是完整可日常使用的系统。厂商模块尚未全部移植，刷入后可能出现无显示/无触摸/无声音/无 WiFi。

## 0. 前提

- 已解锁 bootloader（`fastboot flashing unlock`）；
- 电脑有 `adb` / `fastboot`（Android platform-tools）；
- 已经备份原机 `boot.img`（可从官方 OTA 的 `payload.bin` 解出，或用 `dd` 从分区读出）。

## 1. 获取产物

从 GitHub Actions `kernel-build` 的 artifact 下载：

- `boot-4k.img`（4K 页内核，与当前手机一致）
- `boot-16k.img`（16K 页内核，仅实验）
- `Image`、`config-*.resolved.config`

## 2. 刷入 4K 预览内核

```bash
adb reboot bootloader
fastboot devices
fastboot flash boot boot-4k.img
fastboot reboot
```

如果 bootloader 校验签名失败（`FAILED (remote: 'invalid signature')`），说明启用了 verified boot 校验：

- 需要在已解锁状态下关闭校验（会清空数据，务必先备份）：

```bash
fastboot --disable-verity --disable-verification flash vbmeta vbmeta.img
```

- `vbmeta.img` 需从官方 OTA 解包获得；**不要**用来源不明的 vbmeta。

## 3. 回滚

```bash
adb reboot bootloader
fastboot flash boot stock-boot.img
fastboot reboot
```

如果改过 vbmeta，也要一并刷回原厂 `vbmeta.img`。

## 4. 已知限制

- 厂商 `.ko` 尚未全部就绪：display 的 `msm_drm`、audio 的 `wcd_core/wcd9xxx`、wlan 的 `cnss2/icnss2` 等缺失，刷入后对应功能大概率不可用；
- boot.img 为本地打包（header v4，与官方结构对齐），未做 AVB 签名；
- 16K 版本需要整机（内核+模块+用户态）一起切换，单独刷 16K 内核无法启动。

## 5. 验证记录

- 官方 `boot.img` 头解析：`header_version=4`、`header_size=1584`、`page_size` 固定 4096；
- 打包器 round-trip 已验证字段一致；
- CI 冒烟仅验证 QEMU 内核启动，不代表真机可启动。

## 6. 已验证的产物信息（CI 实测）

- `boot-4k.img`：`kernel_size=43,454,976`、`ramdisk_size=277,991`、`header_version=4`、`header_size=1584`，文件大小 43,741,184（按 4096 对齐）；
- 生成日志（run 53259990131）：`wrote out/boot-4k.img`，sha256 `b10eedb5d09c33946d0ae4d3e3715139e1b7ab32da638449b8982236c300498c`。

## 7. 厂商模块镜像（vendor_dlkm.img）

- 新工作流 `flashable.yml` 汇总内核镜像与厂商 `.ko`，产出 `myron-flashable-4k.zip`：
  - `boot-4k.img`（43,741,184 字节）
  - `vendor_dlkm.img`（ext4，256M，`-L vendor_dlkm`）
  - `modules-list.txt`（模块清单）
- 首次实测（run 53270893288）：包大小 20 MB，含 2 个模块（`leds-qcom-flash.ko`、`msm-eva.ko`）；模块数会随移植推进增加。
- 刷入方式（分区名以设备实际为准）：`fastboot flash vendor_dlkm vendor_dlkm.img`。
