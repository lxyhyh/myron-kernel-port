# mi_cam.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）


## 依赖

- sched-walt

## 函数（按符号表）

```
trace_event_raw_event_cam_set_next_freq
perf_trace_cam_set_next_freq
trace_event_raw_event_cam_freq_calibration
perf_trace_cam_freq_calibration
trace_event_raw_event_camsched_calibrate_cpu_cycles
perf_trace_camsched_calibrate_cpu_cycles
trace_event_raw_event_camsched_read_amu_counter
perf_trace_camsched_read_amu_counter
cam_set_next_freq
trace_raw_output_cam_set_next_freq
trace_raw_output_cam_freq_calibration
trace_raw_output_camsched_calibrate_cpu_cycles
trace_raw_output_camsched_read_amu_counter
micam_ioctl
micam_open
micam_release
cam_cpubg_ceil_freq_show
cam_cpubg_ceil_freq_store
cam_cpubg_nr_cpus_show
cam_cpubg_nr_cpus_store
cam_memstall_max_pct_show
cam_memstall_max_pct_store
cam_memstall_mult_show
cam_memstall_mult_store
micam_calibrate_cpu_cycles
micam_exception_process
micam_read
micam_write
init_module
cleanup_module
```

> 状态：静态反汇编笔记，未重写代码、未编译。

## 语义还原（增量）

- 相机调度：`cam_set_next_freq`（836B）、`micam_calibrate_cpu_cycles`（864B）、`micam_ioctl`。
- 用 tracepoint 记录频率决策：`cam_set_next_freq`、`cam_freq_calibration`、`camsched_calibrate_cpu_cycles`、`camsched_read_amu_counter`。
- 创建 class `micam` + 设备节点 + ioctl，读 AMU 计数器/内存 stall，给相机 CPU 算目标频率。
- 依赖 `sched-walt`；无调试源路径字符串（编译时可能被裁）。

重写要点：读 PMU/AMU 计数与 mem-stall 的接口是私有硬件访问；需要确认在 ACK 7.3 上可用的对应接口，否则功能降级为频率建议。