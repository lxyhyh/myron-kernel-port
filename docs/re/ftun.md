# ftun.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../vendor/xiaomi/proprietary/minet/ftun/ftun_main.c`
- `../vendor/xiaomi/proprietary/minet/ftun/ftun_proc.c`
- `../vendor/xiaomi/proprietary/minet/ftun/ftun_strp.c`
- `../vendor/xiaomi/proprietary/minet/ftun/ftun_sw.c`
- `include/linux/scatterlist.h`
- `include/net/netmem.h`

## 函数（按符号表）

```
tls_init_net
tls_exit_net
tls_init
ftun_setsockopt
ftun_getsockopt
tls_sk_proto_close
tls_sk_poll
tls_update
tls_get_info
tls_get_info_size
tls_write_space
ftun_statistics_seq_show
tls_strp_copyin
tls_strp_flush_anchor_copy
tls_strp_work
tls_get_rec
bpf_exec_tx_verdict
tls_push_record
tls_decrypt_sg
tls_decrypt_done
tls_rx_reader_acquire
tls_rx_rec_wait
tls_decrypt_sw
tls_data_ready
tx_work_handler
tls_sw_push_pending_record
tls_merge_open_record
tls_encrypt_done
update_sk_prot
wait_on_pending_writer
```

> 状态：静态反汇编笔记，未重写代码、未编译。