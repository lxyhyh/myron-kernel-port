# 4KB / 16KB 页面支持

## 现状

- 设备当前内核是 4K 页：`CONFIG_ARM64_4K_PAGES=y`、`CONFIG_ARM64_VA_BITS=39`、`CONFIG_LOCALVERSION="-4k"`。
- 408 个厂商模块、厂商 HAL、/data 的 f2fs 都是按 4K 构建/格式化的。

## 16K 的配置差异（内核层）

arm64 的页大小是编译期常量，16K 与 4K 是两套构建：

| 配置项 | 4K | 16K |
| --- | --- | --- |
| CONFIG_ARM64_4K_PAGES | y | n |
| CONFIG_ARM64_16K_PAGES | n | y |
| CONFIG_ARM64_64K_PAGES | n | n |
| CONFIG_ARM64_VA_BITS_39 | y | **不可用**（39 位只允许 4K） |
| CONFIG_ARM64_VA_BITS_48 | n | y（16K 可用 36/47/48/52） |

已在 `configs/fragment-16k.config` 里固化这组覆盖，`scripts/build-config.sh 16k` 会把它合并到设备实际配置上。

## 内核代码里的 4K 假设

对小米 overlay（2401 文件）的扫描（`scripts/scan-page-size.py`，启发式分类）：

- 命中总数 **1304 处**，涉及 **202 个文件**；其中 `PAGE_SIZE` 引用 1121 处；
- `hardcode4096`（写死 4096）：**59 处 / 33 个文件**；
- `page_shift`（PAGE_SHIFT、>>12）：153 处 / 55 个文件；
- `page_arith`（PAGE_SIZE 参与运算/对齐）：1079 处 / 155 个文件；
- `page_alloc`（按页分配，通常安全）：13 处 / 11 个文件；
- 热点：drivers 1171 处（`drivers/block/zram/zram_drv.c` 单文件 59 处），kernel 58、sound 31、mm 24、net 12。

分类与修法（扫描脚本 `scripts/scan-page-size.py` 会输出逐文件报告）：

| 类别 | 例子 | 修法 |
| --- | --- | --- |
| 缓冲区按页计大小 | `kmalloc(PAGE_SIZE * 4)` | 一般安全，保留 |
| 把页大小当块大小 | 逻辑块/扇区计算 `4096` | 改用 `bdev_logical_block_size()` / `SECTOR_SIZE` |
| 页对齐假设 | `addr & ~(PAGE_SIZE-1)` | 改用 `PAGE_ALIGN()`/`PAGE_MASK` |
| 描述符/环大小 | `num = size >> 12` | 改用 `PAGE_SHIFT` 表达式 |
| 用户态 ABI 结构 | 共享内存页 | 需要 16K 对齐，不能只改内核 |

## 16K 全栈要求（不是内核单独能解决的）

1. **厂商模块**：408 个 `.ko` 必须用 16K 配置重编，否则不能加载。
2. **厂商 HAL / 二进制**：部分库假设 4K 页对齐，需要厂商提供 16K 版本。
3. **文件系统**：内核 16K 可以挂 4K 块的文件系统，但镜像与分区布局要按 ROM 要求。
4. **bootloader**：页大小是内核构建属性，bootloader 不直接限制，但校验/签名链要匹配。

## 本仓库能做到哪一步

- 已做：16K 配置片段、代码假设扫描与分类、CI 里用 16K 配置编译主线 `Image`。
- 未做：厂商代码的 16K 修改（依赖 P3 移植）与真机验证（依赖 P5）。
- 结论：16K 在内核层「可配置、可编译」，在整机层「未验证」。