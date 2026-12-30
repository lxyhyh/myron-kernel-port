# myron 模块分级（Route A 第一步）

数据时间：2026-12-31。脚本：`scripts/classify-modules.py`；明细表：`docs/data/modules.csv`。

## 方法

- 设备清单：`/vendor/lib/modules` 共 408 个条目，过滤后 **402 个 `.ko`**（其余是 modules.* 索引文件）。
- 源码索引（本地 `trees/`，均 gitignore）：
  - `ack-7.3`：ACK android18-7.3-lts（96,590 文件）；
  - `sm8850-modules`：厂商模块源码仓（10,628 文件，Bazel ddk_module + Makefile）；
  - `kernel-sm8850`：vendor/xiaomi/sm8850 overlay（3,260 文件）；
  - `myron-w-oss`：小米公开 overlay（2,401 文件）。
- 匹配规则：Makefile 的 obj-* += foo.o、Kbuild 的 MODULE_NAME、Bazel 的 ddk_module(name=...)，并做 _dlkm 后缀与 - 转 _ 的变体匹配。

## 结果

| 分级 | 数量 | 含义 |
| --- | ---: | --- |
| ack | **66** | ACK/主线内有源码，基本可直接编译 |
| vendor | **287** | 厂商模块源码仓 / vendor overlay 里有源码，需要按 7.3 API 移植 |
| unknown | **49** | 当前四棵树里找不到源码，多为小米私有模块，需要保留原 .ko 或逆向补齐 ABI |

按子系统（前 10）：

| 子系统 | 数量 |
| --- | ---: |
| other | 217 |
| audio | 41 |
| modem | 27 |
| power | 20 |
| usb | 17 |
| wlan | 13 |
| dma/heap | 11 |
| sensors | 10 |
| xiaomi-private | 9 |
| gpu | 8 |

## 无源码的 49 个（unknown）

```
aw882xx_dlkm, bootmonitor, cameralog, cameramsger, cnss_nl, dump_binder, dump_display,
ftun, gpu_freq_stats, gpu_stats, hangdetect, hardwareinfo, hypsys_netlink, io_monitor,
kshrink_slabd, matt, mca_voter, mi_cam, mi_dma_dio, mi_fp, mi_memcheck, mi_ntsync,
mi_reclaim, mi_stack, mi_trace, mi_ubt, mi_ubt_test, mibbr, miicmpfilter, minet, miscore,
mitee_dlkm, node_cache, powersave, printk_enhance, qca_cld3_kiwi_v2, qca_cld3_peach_v2,
qca_cld3_wcn7750, qti_battery_charger, rss_monitor, sc7601, sc8531, sc96281_charger,
sla, smem-mailbox, tango32, task_attribute, ufs_ffu, xm_usb_pri_interface
```

分类判断（启发式）：

- **小米私有/优化类**：mi_*（cam/fp/ntsync/reclaim/stack/trace/ubt…）、minet、miicmpfilter、sla、miscore、powersave、kshrink_slabd、task_attribute、rss_monitor、io_monitor、hangdetect、printk_enhance、matt、mca_voter；
- **有源码但不在当前仓库/名称不同**：aw882xx_dlkm（Awinic 功放）、sc7601/sc8531/sc96281_charger（南芯充电 IC）、tango32（音频 DSP）、smem-mailbox、ufs_ffu、cnss_nl、qca_cld3_*（Wi-Fi 变体）；
- **测试/调试类**：dump_binder、dump_display、gpu_*_stats、hypsys_netlink、ftun、node_cache。

## 对 Route A 的意义（移植顺序）

参照 pad6pro 的 310→56 经验，建议按以下顺序推进：

1. **P0 启动链**：UFS/存储、USB、SMMU/IOMMU、电源/regulator、DMA-heap、binder——这些多数在 ack 或 vendor，优先编过；
2. **P1 可用**：显示（msm_drm）、触控、电池/充电、温控、CPU idle；
3. **P2 常用外设**：音频（41 个，数量最大）、Wi-Fi/BT、传感器；
4. **P3 重资产**：相机（camera/eva/cvp）、视频编解码、安全（qsee/smcinvoke）；
5. **P4 私有增强**：49 个未知模块里真正需要的才处理，其余按 pad6pro 的做法直接舍弃（例如测试/调试类）。

## 说明与坑

- 这是名字匹配：vendor 只代表「有源码」，不代表「能在 7.3 编过」——API 变化仍要逐个子系统处理。
- unknown 中有些其实有源码，只是命名不一致（如 _dlkm 后缀、Bazel 目标名与产物名不同）；后续按子系统人工核对。
- 408 个模块不必全部保留：pad6pro 从 310 砍到 56+7，myron 的 other 类里很可能有大量冗余/异平台模块。
- 真机验证前，任何「移植完成」都只算源码级。

## 模块保留策略（四档，不直接丢）

按 `docs/12-rollback-and-multirom.md` 处理：**必需 / 可选 / 调试 / 不移植**。

- 测试/调试模块（dump、stats、netlink 类）保留编译、按需加载，专门用于功能对比；
- 原厂 `.ko` 永远备份，不删除；
- 回滚镜像与步骤见同文档。

## 二次检索：unknown 从 49 降到 35（2026-12-31 补充）

第一次分级只看 Makefile/Bazel，会漏掉「模块名 ≠ 源文件名」的情况。按文件名在本地树上再搜一遍，**14 个找回了源码**：

| 模块 | 源码位置 |
| --- | --- |
| cnss_nl | sm8850-modules/qcom/opensource/wlan/platform/cnss_genl |
| dump_display | myron-w-oss/drivers/xiaomi/dump_display |
| gpu_freq_stats / gpu_stats | myron-w-oss/drivers/powerinsight |
| hypsys_netlink / mi_stack / mi_trace / mi_ubt / mi_ubt_test / printk_enhance | myron-w-oss/drivers/xiaomi/... |
| mca_voter / qti_battery_charger / sc96281_charger | kernel-sm8850/drivers/power/supply |
| smem-mailbox | sm8850-modules/qcom/opensource/data-kernel |

跨机型检索（GitHub code search）又确认这些在其他 OEM/机型树里有源码：

- `aw882xx_dlkm`：Motorola kernel modules、Nubia sm8650 等；
- `sc96281_charger`：就在 lolipuru 的 sm8850 树里（`drivers/power/supply/mca/.../sc96281/`）；
- `sc7601`：xiaomi sm8735 树；
- `tango32`：klarnet2009/dada-closed-modules、AmanieuSystems/tango32-module；
- `ufs_ffu`：大量 Xiaomi 机型树（`drivers/scsi/ufs/ufs_ffu.c`）。

**剩下 35 个**里，真正难找的是小米私有的那一批：`millet` 类内存冻结、`minet`/`miicmpfilter`/`sla`/`miscore` 网络与调度、`mi_cam`/`mi_fp`、`mi_ntsync`/`mi_reclaim`/`powersave`/`kshrink_slabd`/`rss_monitor`/`task_attribute`/`mibbr`、调试类 `io_monitor`/`hangdetect`/`node_cache`/`cameralog` 等。

结论：所谓「无源码」并不是 49 个铁板一块——**约 15~20 个能靠跨机型开源仓补回，真正只能逆向或在 6.12 上保留的大约 20 个以内**。
