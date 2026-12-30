# 升级手册：7.3 → 8.x（以及任意版本）

目标：换主线基线时，只改第 0 层，其余层用脚本重放并量化冲突。

## 版本约定

- `UPSTREAM_BASE` 记录在 `configs/base-version`（`v7.3`），每次换基线改这里并提交。
- git tag：`base/v7.3`、`milestone/p1-build`，方便对照。
- 补丁顺序由 `patches/*/series` 决定（quilt 风格），不靠人的记忆。

## 版本点前进（7.3.6 → 7.3.11）

ACK 分支的 tip 往往不是最新 stable（当前 ACK 是 7.3.6，stable 已到 7.3.11）。
参照其他项目的做法（如 P8FU 的 `Merge Android 16 kernel LTS 6.12.123`），把 stable 合进来：

```bash
bash scripts/merge-stable.sh v7.3.11 --check   # 只试合并、报告冲突，结束自动 abort
bash scripts/merge-stable.sh v7.3.11           # 无冲突则提交合并
```

有冲突时脚本会列出冲突文件并 abort，工作区保持干净，再人工处理。

## 性能片段（可选）

`configs/fragment-perf.config` 放了几个吃性能的加固项开关（`INIT_ON_ALLOC`、`NR_CPUS` 等），
用法：

```bash
bash scripts/build-config.sh 4k --fragment configs/fragment-perf.config
```

默认不启用，避免改变基线行为。

## 换基线的标准流程

```bash
# 1. 拉新基线（不覆盖旧树，按版本目录并列）
bash scripts/fetch-base.sh v8.3

# 2. 生成配置（4K/16K 各一份）
bash scripts/build-config.sh 4k  --base v8.3
bash scripts/build-config.sh 16k --base v8.3

# 3. 检查补丁能否应用（只检查，不改文件）
bash scripts/apply-series.sh --check --base v8.3

# 4. 生成冲突/风险报告
bash scripts/upgrade-report.sh v8.3 > reports/upgrade-v8.3.md
```

## 冲突处理规则

1. 编译错误优先于冲突：能编译但有 warning 的先记下，不阻塞。
2. 补丁冲突分三类：`API 改名`（照上游改）、`逻辑变化`（回看上游 commit 说明）、`厂商私货`（保留厂商逻辑并在补丁头注释原因）。
3. 每修一批补丁，跑一次 CI；CI 失败不隐瞒，写进 `reports/`。
4. 不把「能 apply」当成「正确」：apply 通过只代表文本没冲突。

## 8.x 需要提前注意的点

- 内核 API 删除/重构（例如 VFS、块层、driver core 的接口变化）会让厂商驱动补丁成批失效，需要用脚本先统计受影响文件。
- Android 层（binder 等）如果仍停在 6.18，8.x 主线同样没有，需要继续保持「自定义兼容层」并跟上游。
- Qualcomm 基座是否支持 8.x 未知，需向高通/项目方确认，不能假设。

## 为什么这套流程能省钱

厂商补丁与主线文件分离后，7.3→8.3 的工作量 = 补丁重放冲突 + 编译错误，而不是「重新读一遍 2401 个文件」。冲突报告给出数字，能直接排期。