# powersave.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../soc-repo/drivers/mihw/powersave/powersave_main.c`
- `../soc-repo/drivers/mihw/powersave/soc_policy_control.c`

## 函数（按符号表）

```
on_policy_update
limit_buf_show
limit_buf_store
limit_buf_update
boost_show
boost_store
boost_update
init_ps_core
init_soc_policy_control
exit_ps_core
exit_soc_policy_control
init_module
cleanup_module
atoi
find_next_max
match_freq_index
msg_alloc_atomic
msg_free
parse_limit_buf
```

> 状态：静态反汇编笔记，未重写代码、未编译。

## 语义还原（增量）

- 仅 sysfs：`/sys/kernel/powersave/{boost,limit_buf}`；工作队列 `powersave_wq`。
- 对每个 CPU `cpufreq_cpu_get()`，用 `freq_qos_add_request/update_request` 加约束；失败打印 `cpufreq_cpu_get failed for CPU %d`。
- `limit_buf`：32 项数组（`parse_limit_buf` 初始化 32×100，循环 32 次），格式 `cpu%d=%d`；按 policy 的 `related_cpus` 掩码把同簇数值传播。
- `boost`：`kstrtouint` 后判断是否 ==1，调 `boost_update`。
- 原始源码：`soc-repo/drivers/mihw/powersave/{powersave_main.c,soc_policy_control.c}`，公开树无。

重写代码：`src/reimpl/powersave/powersave.c`（约 200 行，未编译验证）。
