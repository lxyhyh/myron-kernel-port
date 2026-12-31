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

## 语义还原（增量）

- USB gadget function 驱动，注册 usb function 名 `xmpriusbinterface`（alias 可见）。
- 文件操作：`xm_read`/`xm_write`/`xm_ioctl`，通过 `copy_from_user/copy_to_user` 传递，内部有 `xm_complete_set_string`、延迟工作。
- 日志里出现 `bRequest/wIndex/wValue/wLength` → 处理 EP0 控制请求（function setup）。
- 原始源码：`soc-repo/drivers/usb/gadget/function/xm_usb_pri_interface.c`，公开树无。
- 用途推断：小米私有 USB 接口（可能用于产测/诊断），非日常必需。

重写要点：照 USB function API 实现 alloc_inst/alloc_func/bind/unbind/setup，外加字符设备读写/ioctl。