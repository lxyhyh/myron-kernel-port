# node_cache.ko 反汇编笔记

## 原始源码路径（来自 .rodata 调试信息）

- `../soc-repo/drivers/block/node_cache/node_cache.c`

## 依赖

- zsmalloc

## 函数（按符号表）

```
node_cache_free_workfn
node_cache_shrink_count
node_cache_shrink_scan
vh_remove_mapping
vh_remove_mapping_failed
vh_filemap_get_folio_end
vh_do_new_mount_fc
vh_put_super
node_cache_attach_existing_f2fs
node_cache_put
node_cache_attach
node_cache_shrink_instance
stat_show
max_bytes_show
max_bytes_store
shrink_wmark_show
shrink_wmark_store
comp_ratio_show
comp_ratio_store
comp_enable_show
comp_enable_store
trace_enable_show
trace_enable_store
node_cache_try_enter
node_cache_compress_folio
node_cache_invalid
node_cache_lookup_locked
init_module
cleanup_module
```

> 状态：静态反汇编笔记，未重写代码、未编译。

## 语义还原（增量）

- f2fs node 页压缩缓存：`node_cache_compress_folio` 用 `LZ4_compress_default`，解压用 `LZ4_decompress_safe`。
- 用 vendor hook 接管挂载/回收：`android_vh_do_new_mount_fc`、`android_vh_filemap_get_folio_end`、`android_vh_put_super`、`android_vh_remove_mapping`、`android_vh_remove_mapping_failed`。
- sysfs：`init`、`live_instances`、`comp_enable`，路径疑似 `/sys/kernel/node_cache`。
- 原始源码：`soc-repo/drivers/block/node_cache/node_cache.c`。
- 依赖 `zsmalloc`（可改用 zswap/zram 思路）。

重写要点：shrinker + 每个 f2fs 实例的缓存池 + LZ4 压缩；hook 用于在页回收/挂载时接管。