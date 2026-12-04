<div align="center">

# Experiment-to-Wiki · 科研实验追踪与知识归档

**相隔三个月，再打开项目，你还能说清当初为什么做这个实验吗？**

一个轻量的 Codex skill。用 Git 追踪实验代码，用阶段记录跟进进度。配置和原始输出留在实验目录，方法、证据与结论在 wiki 中持续积累。

[实验生命周期](references/experiment-lifecycle.md) · [Git 工作区](references/project-workflow.md) · [Wiki 约定](references/wiki-workflow.md) · [快速开始](#快速开始)

</div>

## 为什么做 Experiment-to-Wiki

读一个旧实验，通常有两种理由。讨论方法时，你想知道“改了什么、为什么有效、结论在哪些条件下成立”。准备复现时，你才需要找出当时的 commit、配置、seed 和逐例输出。把这些内容都塞进一篇不断增长的笔记，读者得先翻过几屏日志，才能找到当初的问题。

Experiment-to-Wiki 的出发点是 **keep it simple and efficient**。整套流程可以独立使用，无需部署 ARIS。平时讨论一个假设，只需写一页讨论；决定投入资源验证它时，再建立实验记录。项目沿用已有的训练和评测工具，长期维护的是一组可以直接阅读、用 Git 比较改动的文件。

## 从一个问题到一条结论

假设你正在讨论“更长的上下文能改善长序列上的预测吗？”这条研究线索可以这样留下来：

| 什么时候 | 写在哪里 | 留给下一位读者什么 |
| --- | --- | --- |
| 提出猜想 | `wiki/discussion/` | 为什么怀疑上下文太短？还有哪些解释？哪些问题仍有分歧？ |
| 决定做对照 | `experiments/context-window/` | 在同一个 base 上改变窗口长度，记录固定的对照条件、预算、指标和验收方案。 |
| 读完结果 | `wiki/experiments/context-window.md` | 一张带分母的结果表，注明哪些长度区间支持假设、哪些仍缺证据，链接到配置与逐例输出。 |
| 多轮实验后形成综述 | `wiki/formal/` | 研究者明确要求定稿时，综合相关讨论与实验，写清方法、结论及适用范围。 |

这是一个组织示例。即使某组运行失败，读者仍能沿着摘要回到实验记录，区分“观察到退化”和“这一组没有有效结果”。

## 实验怎样推进

每个命名实验在 `experiments/PROGRESS.md` 中追踪。阶段交付后标记“已完成待确认”，由研究者确认下一阶段；在已批准的运行矩阵和预算内，训练与评测可以连续完成。

| 阶段 | 核心问题 | 交付 |
| --- | --- | --- |
| ① 设计 | 什么观察能支持或推翻假设？ | `study.json` 固定 base，`docs/design.md` 记录对照、指标、预算和停止条件 |
| ② 代码 | 实现是否真的改变了设计中的变量？ | 可运行的实验分支、实现差异与验证记录 |
| ③ 运行 | 批准的组合实际跑出了什么？ | 配置、日志、checkpoint、逐例结果，以及失败或遗漏项 |
| ④ 代码归档 | 如何找回并复现当时的实现？ | 精确 commit、工作区、复现命令和验证范围 |
| ⑤ 结果归档 | 数据支持多强的结论？ | 完整统计、异常、排除口径、限制，以及链接回证据的 wiki 摘要 |

**分支标识一版实现，worktree 隔离一个工作现场。** 设计前确认干净的 base 分支和完整 commit。小改动可以在新分支上完成；需要并行开发或已有训练占用目录时，为实验分支使用独立 worktree。代码归档留下可复现的坐标，合并与清理各自单独决定。

## 两个目录，两种阅读深度

```text
experiments/                    # 执行与复现
├── PROGRESS.md                 # 各实验目前推进到哪一步
└── context-window/
    ├── study.json              # base 与开发分支、工作区
    ├── docs/                   # 设计、实现、确认、代码归档、结果报告
    ├── configs/                # 实际运行配置或索引
    └── outputs/                # runs / evaluations / validation / analysis

wiki/                           # 跨实验延续的研究思路
├── discussion/                 # 按日期保留问题、建议、共识与分歧
├── experiments/                # 每组实验一页，提炼方法差异、结果和限制
├── formal/                     # 明确要求定稿的理论、实验展示与综合总结
├── project.md                  # 研究目标和当前计划
├── index.md                    # 文档入口
├── log.md                      # 维护记录
└── AGENTS.md                   # 项目自己的 wiki 约定
```

### 四条组织原则

1. **把细节放在产生它的地方。** 配置、日志和逐例输出随实验保存。重跑写入新位置，保留失败记录；大体积输出留在 Git 之外。
2. **让结论可以反向核查。** Wiki 写清方法差异、适用条件和结果口径，并指向具体证据。遇到可疑数字时，读者能一路查到分母和排除项。
3. **让不同成熟度的想法各有位置。** Discussion 容得下猜想和反对意见；实验页陈述观测；formal 承载经研究者决定写下的综合判断。
4. **让维护成本与问题大小相称。** 状态在 PROGRESS 中维护一次；索引从文档生成。补一个链接就改一处，值得投入算力的问题才进入实验流程。

## 快速开始

将仓库克隆到 Codex 的 skills 目录，保留技能的调用名：

```bash
git clone https://github.com/MJianM/experiment-to-wiki.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/research-project-management"
```

在研究项目中打开新的 Codex 会话，可以这样开始：

> 使用 $research-project-management，整理我们关于上下文窗口的讨论，保留分歧和待验证问题。

也可以直接运行只读结构检查。CLI 使用 Python 3.10+ 标准库，在研究项目根目录执行：

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/research-project-management/scripts/manage.py" \
  --root "$PWD" check
```

`new-experiment` 可以预览实验模板，`wiki-index --check` 可以检查索引是否过期。分支创建、资源投入和正式定稿由研究者决定。完整参数与写入行为见[技能说明](SKILL.md)。
