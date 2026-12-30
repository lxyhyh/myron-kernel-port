# patches

按子系统分目录，每个目录一个 `series`（quilt 风格，一行一个补丁，`#` 开头是注释）。

| 目录 | 内容 |
| --- | --- |
| 16k/ | 页大小相关补丁（配置片段、代码修正） |
| android/ | Android 平台层移植（binder、dmabuf heaps、vendor hooks）——待办 |
| myron/ | 小米 overlay 的分批移植——待办 |

补丁都是**对着主线树**生成/应用的（`git apply`），不要对着 overlay 树。每个补丁头部写清来源与原因。

当前只有 16k 下的配置片段补丁：小，但能在 CI 里被真实应用与使用，不做「看起来很多、实际没编译过」的补丁。