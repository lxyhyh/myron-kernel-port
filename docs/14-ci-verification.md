# CI 对照检查结果（2026-12-31）

## ACK 7.3 构建（run 52904447350）

- 结果：**success**，4K 与 16K 两个 job 都通过；
- 耗时：04:52:51 → 05:18:38 UTC，约 **26 分钟**（比预期快）；
- 产物：

| 产物 | 大小/内容 |
| --- | --- |
| 4K Image | 37,147,136 字节 |
| 16K Image | 37,786,112 字节 |
| 4K 配置 | `CONFIG_ARM64_4K_PAGES=y`、`VA_BITS=39` |
| 16K 配置 | `CONFIG_ARM64_16K_PAGES=y`、`VA_BITS=48` |
| 模块 | `CONFIG_MODULES=y`（没被关掉） |

- `scripts/compare-build.sh` 结论：**PASS**（镜像 >5MB、页大小正确、模块开启）。

## 之前失败的根因（已修复）

| 报错 | 原因 | 修复 |
| --- | --- | --- |
| `dwarf.h not found` | 缺 `libdw-dev` | 安装依赖 |
| `No rule to make target 'abi_symbollist.raw'` | 设备配置 `CONFIG_UNUSED_KSYMS_WHITELIST` 指向 kleaf 生成的文件 | CI 片段清空 whitelist + 关 TRIM_UNUSED_KSYMS |
| `No rule to make target 'protected_module_names_list'` | `CONFIG_MODULE_SIG_PROTECT_LIST` 指向小米私有文件 | CI 片段关闭 MODULE_SIG_PROTECT |
| 失败却显示 success | `make | tee` 没有 pipefail | 构建步骤加 `set -o pipefail` |

## 冒烟测试（QEMU）

已用新工作流触发：先编译 4K（带缓存），再编 16K，然后各自 `qemu-system-aarch64 -accel tcg` 启动，串口日志必须出现 `BOOT_TEST_OK`、`Linux version 7.3`，且无 panic/oops。

结果出来后补在本文件。
