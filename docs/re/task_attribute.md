# task_attribute.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）


## 依赖

- sched-walt

## 路径/接口

- /proc/sys/task_attribute/

## 函数（按符号表）

```
find_best_packing_cpu_load_balanced
find_best_packing_cpu_adaptive
record_pack_to_cpu
is_cpu_suitable_for_packing
sys_miui_power_enhance_handler
miui_walt_cluster_packing_decision
init_module
cleanup_module
```

## 厂商导入符号

- miui_cluster_packing_callback
- oem_corectl_cpu_busy

> 状态：静态反汇编笔记，未重写代码、未编译。

## 语义还原（增量）

- 核心函数：`miui_walt_cluster_packing_decision`（684B）、`find_best_packing_cpu_adaptive`（1416B）、`find_best_packing_cpu_load_balanced`（312B）、`is_cpu_suitable_for_packing`、`record_pack_to_cpu`。
- 导入：`miui_cluster_packing_callback`、`oem_corectl_cpu_busy`（来自 sched-walt），`register_sysctl_sz`。
- 导出/注册：`/proc/sys/task_attribute/` 下 11 个开关（cluster_packing_enabled_globally、mode、debug、util_threshold、cpu_load_threshold、freq_threshold、skip_cpu0、sticky_enabled/threshold、spread_threshold、migrate_throttle）。
- 依赖 `sched-walt`（overlay 里有 WALT 源码），但模块本体逻辑（选择搬核目标）需要重写。

重写要点：按 WALT 导出的 runnable/利用率回调，实现「同簇负载均衡」与「自适应搬核」两个模式。