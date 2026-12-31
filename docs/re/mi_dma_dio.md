# mi_dma_dio.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../soc-repo/drivers/dma-buf/heaps/mi_dma_dio.c`

## 依赖

- debug_symbol,qcom_dma_heaps

## 模块参数

- gather_limit

## 函数（按符号表）

```
dma_dio_file_work_thread
dma_dio_ioctl
dma_dio_open
dma_dio_release
dma_dio_declare_file_read
dma_dio_gather_file_page
dma_dio_cancel_file_read
dma_dio_end_file_read
dma_dio_alloc_size
init_module
cleanup_module
```

> 状态：静态反汇编笔记，未重写代码、未编译。