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

## 配置对照：设备实机配置 vs CI 构建配置

用 `out/ok/kernel-4k/out/config-4k.resolved.config` 对比 `configs/myron-6.12-stock.4k.config`：

| 项 | 数量 |
| --- | ---: |
| 实机配置符号 | 6,508 |
| CI 解析后符号 | 6,821 |
| 实机有、CI 没有（dropped） | 295 |
| CI 有、实机没有（added） | 608 |
| 值变化（changed） | 21 |

### 发现的问题（重要）

1. **CI 片段把 `DEBUG_INFO_BTF` 关了，连带关掉 `SCHED_CLASS_EXT`**：sched_ext 依赖 BTF；所以 CI 编出来的内核没有 sched_ext。这是 CI 片段造成的，不是 7.3 本身的问题。
   - `CONFIG_MI_SCHED_EXT`（小米调度扩展）同样在 ACK 7.3 里不存在，属于厂商私有配置，需单独移植。
2. **`CONFIG_MODULE_SIG_PROTECT` 被关、`SHA1 -> SHA256`**：前者是小米私有构建文件依赖，CI 必须关；后者是 ACK 7.3 的 Kconfig 选择。
3. **295 个实机符号在 ACK 7.3 里消失**，抽样分类：
   - 上游重命名/移除：`ARM64_PAN`（7.x 改为默认启用，无独立符号）、`CRYPTO_FIPS140_MOD`（改名）、`IP_NF_*` legacy 一批（7.x 清理 iptables legacy）；
   - CI 片段导致：`RUST*`、`SCHED_CLASS_EXT`、`MODULE_SIG_PROTECT*`、`TRIM_UNUSED_KSYMS`、`DEBUG_INFO_BTF*`；
   - 其余需要逐项人工确认（下一步）。
4. **新增 608 个符号**：ACK 7.3 新增的配置项，属于正常演进。

### 结论

- 构建层面：4K/16K 都能产出 Image，页大小正确，配置转换可用；
- 配置层面：**还不能当作设备内核的等价配置**，CI 片段为了速度和可构建性砍了 Rust/BTF/sched_ext/模块签名保护，后续要做一份「高保真配置」构建（只保留必需的变通）。

## 冒烟结果（2026-12-31 18:34，run 52948853366）

用 `gh run download` 复用 run `52932812753` 的构建产物（未重新编译内核）：

| 页面大小 | 结果 | 证据 |
| --- | --- | --- |
| 4K | ✅ PASS | `Freeing unused kernel memory` → `Run /init as init process` → `BOOT_TEST_OK`，无 panic/BUG/Oops |
| 16K | ✅ PASS | `Run /init as init process` → `BOOT_TEST_OK`；`initcall late_trace_init`/`security_initcall_late_sync` 等全部返回 0 |

注意：16K 第一次跑（run 52947195545）在 2.24s 后卡住无输出，加 `initcall_debug ignore_loglevel` 后通过。
初步判断与 init 阶段的时序/串口输出有关（不是 panic），需要再跑一次无调试参数确认稳定性。

## 已知告警（不阻塞）

`icc_debugfs_client_init` 调 `debugfs_create_str` 触发 2 条 WARNING（fs/debugfs/file.c:1079），ACK 7.3 自身行为，不影响启动。
