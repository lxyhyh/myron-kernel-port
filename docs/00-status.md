# 当前状态与下一步

更新时间：2026-12-31

## 已完成

1. **设备取证**：通过 Shizuku adb shell 读取系统属性、/proc/cmdline、/proc/config.gz、/vendor/lib/modules（证据在 `evidence/`）。
2. **基线拉取**：已改用 **ACK android18-7.3-lts**（Android 公共内核 7.3，含 Android 平台层；此前误用 torvalds 裸主线，已纠正）。拉取脚本 `scripts/fetch-ack.sh`，本机路径 `trees/ack-7.3`。
   - 对照：torvalds 裸主线 v7.3 仍在 `trees/linux-7.3`，只用于文件级对比。
   - 参考项目证明 7.3 可行：rothko（K70 Ultra）、OnePlus 13、平板 6 Pro（Route A + 310 模块审计），见 `docs/08-references.md`。
3. **厂商源码拉取**：小米 `myron-w-oss` 分支，2401 文件 / 35MB，提交 eb876f2。
4. **配置基础**：设备实际内核配置导出为 `configs/myron-6.12-stock.4k.config`（8162 行）。
5. **页大小盘点**：厂商 overlay 里 1121 处 PAGE_SIZE、59 处硬编码 4096，分类报告由 `scripts/scan-page-size.py` 生成。
6. **工程化**：源码拉取、配置拼装、升级报告、静态审计脚本；GitHub Actions 在云端做 4K/16K 交叉编译，并在 QEMU(TCG) 里做启动冒烟（串口出现 BOOT_TEST_OK 且无 panic 才算过）。

## 未完成（以及为什么）

| 事项 | 阻塞原因 |
| --- | --- |
| 厂商 overlay 移植到 7.3 | 依赖 Qualcomm soc-repo 的私有头文件/API，且无法编译验证 |
| Qualcomm 驱动基座 | CodeLinaro `clo/la/kernel/msm-6.12` 需要授权账号，公开不可得 |
| Android 平台补丁（binder、dmabuf heaps 等） | 主线 v7.3 不含；Google 的 android-mainline 仍停在 6.18-rc6 |
| 408 个预编译模块的替换 | 必须用完整厂商源码重编，当前源码不完整 |
| 可刷镜像 / 开机验证 | 用户要求本地不编译、不测试；且缺完整厂商机产物 |
| CI 实际跑通 | 工作流已提交并触发，但 GitHub 托管 runner 一直未分配（排队 10~30 分钟不启动），当前没有运行日志 |

## 下一步建议的顺序

1. 取得 Qualcomm msm-6.12（或更高）授权源码，补齐 soc-repo。
2. 按 `docs/03-porting-plan.md` 的 P2/P3 分批移植 overlay，先做无 msm 依赖的叶子驱动。
3. 每批移植都让 CI 编译（主线 + 补丁），失败的模块降级为「待办」而不是硬塞。
4. 16K 全栈验证需要真机 + 全量模块；在此之前 16K 只能证明「主线能编译」。

## 给下一个接手的人

- 先读 `docs/01-facts.md` 和 `docs/02-constraints.md`，不要跳过约束直接开工。
- 一切结论以 `evidence/` 里的原始文件为准；文档中的推断会标明「推断」。
- 不编译就不要写「能开机」「已验证」。