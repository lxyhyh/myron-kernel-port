# powersave.ko 反汇编笔记

- 大小：29,872 字节；.text 约 1.4K；19 个函数。
- 调试路径（.rodata 里的源文件名）：../soc-repo/drivers/mihw/powersave/powersave_main.c、soc_policy_control.c。
  → 公开的同平台 overlay（myron-w-oss / kernel-sm8850 / sm8850-modules）里没有这两个文件，drivers/mihw 是空目录。

## 接口

- 只有 sysfs，没有 /dev、ioctl、proc。
- 类名为 powersave，属性：boost、limit_buf（来自 .rodata 字符串）。
- 工作队列名 powersave_wq，初始化函数 init_ps_core、init_soc_policy_control。

## 语义（由符号 + 反汇编还原）

1. init_soc_policy_control()：对每个 CPU 调 cpufreq_cpu_get，按 policy 建 freq_qos 约束（导入符号 freq_qos_add_request/update_request/remove_request），失败打印 cpufreq_cpu_get failed for CPU %d。
2. limit_buf：32 项数组（parse_limit_buf 里出现 32×100 的初始化和 32 次循环）。字符串格式是 cpu%d=%d，每项初始 100；解析后按 cpufreq policy 的 related_cpus 掩码把同簇 CPU 的值传播（__sw_hweight64 + 掩码遍历）。
3. boost：单值（kstrtouint 后 boost_store 判断是否 ==1，调 boost_update），推测是「性能优先」开关，改 freq_qos 的 min 约束。
4. on_policy_update()：444 字节，在策略变化时把上述约束重新应用。

## 重写要点（约 300 行）

- cpufreq_cpu_get() + freq_qos_add_request(&policy->constraints, FREQ_QOS_MIN/MAX, ...)；
- kobject powersave + sysfs_create_groups，两个 attribute（boost、limit_buf）；
- limit_buf 解析：cpu%d=%d，默认 100，按 policy->related_cpus 传播；
- 只依赖主线 cpufreq/freq_qos API，不需要厂商私有符号，可移植性最好。
