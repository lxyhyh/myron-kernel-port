# xm_usb_pri_interface.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../soc-repo/drivers/usb/gadget/function/xm_usb_pri_interface.c`
- `include/linux/thread_info.h`

## 函数（按符号表）

```
put_xm_dev
xm_complete_setup_noop
xm_complete_set_string
xm_uevent_work_fn
xm_read
uaccess_ttbr0_disable
xm_write
xm_ioctl
xm_open
xm_release
xmpriusbinterface_alloc_inst
xm_set_inst_name
xm_free_inst
xm_start_work
xm_getprotocol_work
xm_sendstring_work
xmpriusbinterface_alloc
xm_function_bind_configfs
xm_function_unbind
xm_free
xm_function_set_alt
xm_req_match
xm_function_disable
xm_setup
xm_attr_release
android_xm_disconnect
android_xm_req_match_composite
android_xm_setup_composite
init_module
cleanup_module
```

> 状态：静态反汇编笔记，未重写代码、未编译。