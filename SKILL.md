---
name: research-project-management
description: Use when establishing or maintaining a research project's experiment lifecycle, base branches/worktrees, approval records, progress tracking, or discussion/experiment/formal wiki. Ordinary coding, result analysis, and directory questions do not require the full lifecycle.
---

# 科研项目与 Wiki 管理

维护一套可追溯、由用户控制阶段推进的研究工作流程。Skill 提供流程和模板；项目文件保存实际目标、配置、状态和授权。先遵循平台指令、用户当前明确要求与项目现行约定，不把 skill 调用解释为训练、合并或重组授权。

## 先识别本次工作

读取相关项目 AGENTS、Wiki 规则、PROGRESS 与本次实验的设计/确认记录。先用文件和对话确认事实，不重复询问已有明确授权。只加载本次需要的参考：

| 请求 | 操作范围与参考 |
|---|---|
| 建立管理结构、调整 base 或工作区 | [项目工作流程](references/project-workflow.md)；已有项目先给适配方案，未获授权不重排目录 |
| 开始实验、推进阶段、归档 | [实验生命周期](references/experiment-lifecycle.md)；核对 base、交付与本次阶段授权 |
| 整理讨论、更新实验 Wiki、正式总结 | [Wiki 工作流程](references/wiki-workflow.md)；只维护请求涉及的内容 |
| 检查结构、生成实验模板、核对索引 | 下述 CLI；执行前明确项目根目录 |

介绍目录、修改一处链接、解释理论不需要启动五阶段流程。研究想法讨论先记入 discussion，不因为讨论方法就选择 base 或创建实验。训练方法、指标口径和资源调度由项目决定；不依赖外部编排框架或自动通知服务。

## 必须保留的决策边界

- 新实验设计前确认 base 分支、精确 commit、工作区及开发策略。小兼容改动可用新分支，大改动用新分支和独立 worktree；不自行决定或预建常驻工作区。
- 设计 → 代码 → 运行（训练及评测）→ 代码归档 → 结果归档。每阶段完成后记录“已完成待确认”，下一阶段需单独明确确认；已确认的当前阶段内继续执行，不反复索要同一批准。
- “测试通过”“训练已完成”“帮我整理下一步”不是后一阶段的批准。笼统的“帮我归档”需根据现有阶段和记录明确本次归档范围，不能顺带跨越代码归档和结果归档。
- 不把归档解释为 merge、cherry-pick、删除分支/worktree。只有明确请求才执行这些独立动作。
- formal 正文仅在明确要求生成或实质更新时处理；讨论结束、实验完成、维护 Wiki 均不自动触发。
- 保留原始产物、失败与异常结果；未执行项、未知历史 base 和缺失审批如实标注。讨论中的 agent 建议不得写成用户共识。

## 状态与项目规则

实验目录的 study.json、详细文档和 PROGRESS 是实际记录，Wiki 是摘要与导航；不得新增第二份状态数据库或全局 registry。检查通过不能自动更改阶段或写入批准。

采用本 skill 的项目仍在根/实验/Wiki AGENTS 中保留简短核心约束和本地特例，使未安装技能的环境也可理解边界。不要原样复制本技能全文，或在未要求时修改全局规则。项目路径、算法名、训练命令、数据数量与特殊统计口径留在项目内。

## 轻量 CLI

Python 3.10+，仅标准库。使用实际技能目录调用 `python <skill-directory>/scripts/manage.py --root <project-root> ...`，不依赖可执行位。它不管理 Git 分支、训练、合并或批准。

- `check`：只读检查结构、实验声明必填字段、阶段文档、文件链接、Git 状态及已跟踪输出。报告中的 warning 需人工核对；检查不验证研究质量、授权真实性或所有 Markdown 锚点。
- `init`：默认预览（也接受 `--dry-run`），加 `--write` 仅补齐缺失的标准目录与根文档模板（`AGENTS.md`、`PROGRESS.md`、`wiki/` 根文档），绝不覆盖已有文件，不操作 Git。已有项目先给适配方案，获授权后再用。
- `new-experiment NAME --base-branch BRANCH --base-commit FULL_HASH --base-worktree ABS_PATH --development-branch NEW_BRANCH --development-worktree ABS_PATH [--family FAMILY]`：默认预览（也接受 `--dry-run`）。确认已从用户取得本次 base/策略授权后，才加 `--write`。base 必须干净且 branch/HEAD/commit 一致，目标不可已存在，开发分支名应尚未创建。先生成文档，再按已确认策略单独创建 Git 分支/worktree；CLI 不创建它们。
- `wiki-index --check`：默认只读，列出预期索引，过期返回非零。`--write` 只更新 index.md 中带标记的生成区，保留其他正文；第一次添加区块后人工处理重复的旧目录。实验状态只读取文档显式的 `状态：` 行，不推断完成。

写入后 agent 检查实际 diff，按真实对话补录 approvals，手动更新 PROGRESS、Wiki 占位页及维护日志。CLI 不冒充这些判断，也不会修改 formal。一个命令成功不代表整个实验阶段已交付。

## 模板与验证

[实验生命周期](references/experiment-lifecycle.md) 说明 `assets/templates/experiment/` 的五篇文档；[Wiki 工作流程](references/wiki-workflow.md) 说明讨论、实验摘要模板。模板中的待填写项不是授权或事实。已有项目模板优先，适配前不要覆盖。

每次交付说明修改范围、具体文件、已验证内容和仍待确认的下一步。修改 CLI 后运行 `python -m unittest discover -s <skill-directory>/tests -v`。技能格式用 skill-creator 的 quick_validate.py 检查；实际流程还需情景验证，格式通过不等于行为已验证。
