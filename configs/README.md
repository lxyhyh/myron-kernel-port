# configs

| 文件 | 用途 |
| --- | --- |
| base-version | 当前锁定主线版本（脚本读取） |
| myron-6.12-stock.4k.config | 设备实机 /proc/config.gz 原样导出（4K），只读证据，不要手改 |
| fragment-16k.config | 16K 覆盖项（合并到实机配置上） |
| fragment-ci.config | CI 专用（关 WERROR，避免工具链 warning 挡住验证） |

拼配置不靠手改 `.config`，用 `scripts/build-config.sh`。