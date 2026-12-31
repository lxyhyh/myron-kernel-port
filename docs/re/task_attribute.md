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