# 缺失模块准确清单（同平台符号级核对）

规则：只在 sm8850/canoe 同平台源码树里查——myron-w-oss（小米公开 overlay）、kernel-sm8850（社区同平台）、sm8850-modules；不跨机型。
方法：用 `.ko` 里唯一的函数符号（长度 > 9、非 init/cleanup 等通用名）做源码匹配，要求同一目录命中 ≥2 个符号。

## 结论（14 个原「缺失」模块）

### 有源码，可直接纳入构建（3 个）

| 模块 | 源码 |
| --- | --- |
| bootmonitor | `myron-w-oss/drivers/xiaomi/bootmonitor/` |
| mi_memcheck | `myron-w-oss/drivers/xiaomi/memcheck/` |
| mi_ntsync | `myron-w-oss/drivers/misc/ntsync.c`（7.3 主线也内置 ntsync，可替代） |

### 同平台树里没有源码（11 个）

```
ftun, hangdetect, io_monitor, kshrink_slabd, mi_cam, mi_dma_dio,
node_cache, powersave, sc8531, task_attribute, xm_usb_pri_interface
```

补充：

- `task_attribute`：模块本体没有源码，但它依赖的 WALT 调度器在 overlay（`kernel/sched/walt/`）里，只有 sysctl 部分；模块本体需重写。
- `mi_ntsync`：7.3 主线已有 ntsync（`drivers/misc/ntsync.c`），优先用主线版本。
- `sc8531`：同平台只有 `sc8581`（不同充电泵芯片），不能混用。
- 之前误判的原因：按「模块名 = 文件名」匹配，`bootmonitor` 实际文件是 `boot_monitor.c`，`mi_memcheck` 是 `memcheck_mod.c`，`mi_ntsync` 是 `ntsync.c`。

## 但这 11 个的规模都不大

从 .text 大小看：`powersave`/`kshrink_slabd` < 1K，`mi_dma_dio` 1K，`task_attribute` 1K，`xm_usb_pri_interface` 2K，`node_cache` 2K，`ftun` 3K，`mi_cam` 5K，`sc8531` 6K，`io_monitor` 10K，`hangdetect` 4K。
反汇编重写工作量可控，优先做小的、影响大的。

## CI 重要更正

之前 ACK 构建显示的 `success` 是**假成功**：

- 失败原因：`scripts/gendwarfksyms` 需要 `dwarf.h`，runner 没装 `libdw-dev`；
- 工作流里 `make ... | tee log` 没有 `pipefail`，make 失败被 `tee` 的退出码掩盖，步骤仍报 success。

已修复：安装 `libdw-dev pkg-config`，给构建步骤加 `set -o pipefail`。新构建已触发（run `52896933502`）。
