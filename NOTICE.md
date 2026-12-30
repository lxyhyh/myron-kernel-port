# 许可证分层说明

这个仓库里混了三类东西，许可证**不同**，不能一律用 MIT：

| 内容 | 许可证 | 说明 |
| --- | --- | --- |
| 本仓库自有文件（scripts/、docs/、.github/、README.md、LICENSE） | MIT | 见 LICENSE |
| 内核补丁（patches/）与内核配置（configs/*.config） | GPL-2.0 | 它们是 Linux 内核的衍生物；Linux 是 GPL-2.0，不能改成 MIT |
| 小米厂商 overlay（trees/myron-w-oss，含 COPYING） | GPL-2.0 | 小米仓库自带 GPL-2.0；不是本仓库的版权 |
| Qualcomm 驱动 | 未取得 | CodeLinaro msm-6.12 需要授权账号，非公开；若取得按其许可执行 |
| 其他引用项目 | 按其原许可证 | 若引用 AGPL 项目，则相应部分按 AGPL，不得以 MIT 覆盖 |

一句话：**MIT 只覆盖我们自己的工具和文档；内核代码随 Linux 走 GPL-2.0。** 把 GPL 代码「改成 MIT」在法律上无效。
