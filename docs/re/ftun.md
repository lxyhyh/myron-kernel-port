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

## 语义还原（增量）

- TCP ULP（`tcp-ulp-ftun`）加密隧道：复用内核 TLS 框架（`tls_sw_sendmsg`、`tls_strp_check_rcv`、`tls_decrypt_sg`），加自定义 `ftun_sw_recvmsg`/`ftun_setsockopt`/`ftun_getsockopt`。
- 依赖 netlink/sk_data_ready trace、BPF（`bpf_exec_tx_verdict`）、kvmalloc。
- 原始源码：`vendor/xiaomi/proprietary/minet/ftun/{ftun_main,ftun_proc,ftun_strp,ftun_sw}.c` —— 位于厂商 proprietary 目录，公开树无。
- 用途推断：小米自有网络加速/隧道（minet 体系），对日常功能非必需。

重写要点：如果要保留，等价实现可以基于内核 TLS ULP 写一个精简版；否则建议放弃。