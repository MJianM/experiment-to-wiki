<div align="center">

<img src="assets/banner.svg" alt="Experiment-to-Wiki Banner" width="100%" />

<br />

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-38BDF8?style=flat-square)](SKILL.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B_标准库-60A5FA?style=flat-square)](scripts/manage.py)
[![Dependencies](https://img.shields.io/badge/外部依赖-零依赖-34D399?style=flat-square)](scripts/manage.py)
[![Workflow](https://img.shields.io/badge/工作流-人工确认五阶段-A78BFA?style=flat-square)](references/experiment-lifecycle.md)
[![Storage](https://img.shields.io/badge/存储方式-纯_Git_+_Markdown-F472B6?style=flat-square)](references/wiki-workflow.md)

<p>
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<p>
  <a href="#为什么做-experiment-to-wiki">设计动机</a> ·
  <a href="#工作流一览">工作流一览</a> ·
  <a href="#五阶段实验生命周期">五阶段周期</a> ·
  <a href="#两个目录两种阅读深度">目录架构</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#轻量-cli">轻量 CLI</a>
</p>

</div>

---

> **相隔三个月，再打开研究项目，你还能说清当初为什么做这个实验——并把每个数字一路追溯到当时的 commit、配置和 seed 吗？**

**Experiment-to-Wiki**（`research-project-management`）是一个轻量、纯 Git 原生的 **Agent Skill**（兼容 Codex、Claude Code、Antigravity、Cursor 及其他支持 `SKILL.md` 的客户端）。它将**执行配置与原始产物**留在 `experiments/`，把**方法差异、证据与结论**沉淀到结构化的 `wiki/`，并在每个关键节点保留严格的人工确认边界。

---

## 为什么做 Experiment-to-Wiki

翻看一个旧实验，通常只有两种目的：
- **讨论方法时**，你想知道*改了什么、为什么有效、结论在哪些条件下成立*。
- **准备复现时**，你才需要找出当时的*精确 commit、配置、seed、算力预算与逐例输出*。

把这两类内容塞进一篇不断拉长的笔记，读者得先翻过几屏日志才能找到最初的问题。**Experiment-to-Wiki** 坚持 **keep it simple and efficient**：纯 Markdown + Git，无需部署外部编排服务，不引入第二份状态数据库。

| AI 辅助科研常见痛点 | 使用 Experiment-to-Wiki 后 |
| --- | --- |
| *“Table 2 到底是哪个 commit 跑出来的？”* | 新实验设计前先在 `study.json` 固定干净的 **base 分支 + 完整 commit + 工作区**。 |
| *Agent 擅自开跑高成本训练，或悄悄改写正式定稿。* | 阶段之间设有**严格人工确认门控**；`wiki/formal/` 仅在明确要求时才写正文。 |
| *重跑覆盖了旧产物，失败 seed 和分母口径丢失。* | 原始配置、日志与失败记录一律保留；重跑写新子目录；结果表强制注明分母与排除口径。 |
| *重型实验管理平台难以迁移到远程集群。* | **纯文件 + 仅依赖 Python 标准库的轻量 CLI**（`init`、`check`、`new-experiment`、`wiki-index`），在 `LC_ALL=C` 的 HPC 节点也能稳定运行。 |

---

## 工作流一览

```mermaid
flowchart LR
    D["💬 wiki/discussion/<br/>猜想、讨论与分歧"] -->|"决定投入算力"| G0{{"🔐 确认干净 Base<br/>与分支 / Worktree"}}
    G0 --> S1["① 设计<br/>study.json + design.md"]
    S1 -->|"用户确认"| S2["② 代码<br/>implementation.md"]
    S2 -->|"确认矩阵与预算"| S3["③ 运行<br/>训练与评测"]
    S3 -.->|"发现 Bug · 确认回退"| S2
    S3 -->|"用户确认"| S4["④ 代码归档<br/>code-archive.md"]
    S4 -->|"用户确认"| S5["⑤ 结果归档<br/>results.md"]
    S5 --> W["📊 wiki/experiments/<br/>带证据链的实验摘要"]
    W -.->|"仅明确要求时触发"| F["📘 wiki/formal/<br/>正式理论与综合总结"]
```

### 从一个问题到一条结论

假设你正在研究：“更长的上下文窗口能改善长序列预测吗？”这条研究线索会自然沉淀为：

| 阶段时机 | 记录位置 | 留给未来读者的价值 |
| --- | --- | --- |
| **提出猜想** | `wiki/discussion/` | 为什么怀疑上下文太短、还有哪些替代解释、哪些问题仍有分歧（明确区分 agent 建议与用户共识）。 |
| **决定做对照** | `experiments/context-window/` | 在同一个锁定的 base commit 上改变窗口长度，记录固定对照条件、指标、seed、预算与停止条件。 |
| **读完实验结果** | `wiki/experiments/context-window.md` | 带计数与分母的结果表，写清哪些长度区间支持假设、哪些仍缺证据，直接链接到配置与逐例输出。 |
| **多轮实验后综述** | `wiki/formal/` | **仅在研究者明确要求定稿时**，综合多篇讨论与实验，形成带适用范围的正式总结。 |

---

## 五阶段实验生命周期

每个命名实验在 `experiments/PROGRESS.md` 中追踪。阶段交付后标记为 **已完成待确认**，由 agent 输出四项精简交付确认卡（本阶段交付物与路径、已验证内容与限制、未执行项、请求确认的下一阶段范围与预算），等待研究者确认后再推进。

| 阶段 | 核心问题 | 交付物 |
| --- | --- | --- |
| **① 设计** | 什么观察能支持或推翻假设？ | `study.json` 固定 base；`docs/design.md` 记录对照、指标、seed、预算与停止条件 |
| **② 代码** | 实现是否真的改变了设计中的变量？ | 可运行的实验分支/worktree、`docs/implementation.md`、差异摘要与获授权短验收 |
| **③ 运行** | 批准的运行矩阵实际跑出了什么？ | 配置、日志、checkpoint、逐例输出，以及如实记录的失败或遗漏项 |
| **④ 代码归档** | 如何找回并复现当时的实现？ | `docs/code-archive.md`，记录精确 commit、分支/worktree、复现命令与验证范围 |
| **⑤ 结果归档** | 数据究竟支持多强的结论？ | `docs/results.md` 完整统计、异常、排除口径、限制，以及链接回证据的 `wiki/experiments/<name>.md` |

> [!IMPORTANT]
> **必须守住的决策边界**
> - “测试通过”、“训练已完成”、“帮我整理下一步”**不是**下一阶段的批准。
> - 在已确认的运行矩阵与预算内，训练完成后可连续执行评测；但超预算重试、增减 seed、改配置或发现 bug 回退必须重新确认。
> - **归档绝不隐含** `git merge`、`cherry-pick` 或删除分支/worktree，这些都是独立动作。
> - 普通编码、修一处链接或解释理论**不启动**五阶段流程。

---

## 两个目录，两种阅读深度

```text
experiments/                       # 执行与复现
├── AGENTS.md                      # 本地执行规则、训练/评测入口与集群说明
├── PROGRESS.md                    # 所有实验的手动阶段权威表
└── context-window/
    ├── study.json                 # 锁定的 base commit 与开发分支/worktree
    ├── docs/                      # design / implementation / approvals / code-archive / results
    ├── configs/                   # 实际运行配置或外部存储路径 manifest
    └── outputs/                   # runs / evaluations / validation / analysis（不入 Git）

wiki/                              # 跨实验延续的研究思路
├── AGENTS.md                      # 本地 Wiki 约定与 formal 边界
├── project.md                     # 总体目标、已确认计划 vs 候选建议
├── index.md                       # 文档总入口（保留正文 + 自动维护标记区）
├── log.md                         # 带时间戳的维护日志
├── discussion/                    # YYYYMMDD-简要标题.md：猜想、共识与分歧
├── experiments/                   # 每组实验一页，提炼方法差异、结果和限制
└── formal/                        # 仅明确要求定稿的理论、实验展示与综合总结
```

### 四条组织原则

1. **把细节放在产生它的地方。** 配置、日志和逐例输出随实验保存且留在 Git 之外；重跑写入新目录，绝不覆盖失败记录。
2. **让结论可以反向核查。** Wiki 写清方法差异、适用条件和结果口径并指向真实证据，遇到可疑数字可一路查回分母与排除项。
3. **让不同成熟度的想法各有位置。** `discussion/` 容得下猜想与反对意见；`experiments/` 陈述观测；`formal/` 承载研究者拍板的综合判断。
4. **让维护成本与问题大小相称。** 状态只在 `PROGRESS.md` 维护一次；索引从文档自动生成。改链接就改一处，值得投入算力的问题才进五阶段流程。

---

## 快速开始

### 1. 安装 Skill

将仓库克隆到 Agent 的 skills 目录（保留目录名 `research-project-management`）：

```bash
# Codex
git clone https://github.com/MJianM/experiment-to-wiki.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/research-project-management"
```

> [!TIP]
> **使用 Claude Code、Antigravity、Cursor 等支持 `SKILL.md` 的客户端？**
> 直接克隆到对应客户端的 skills 目录（如 `~/.claude/skills/research-project-management` 或工作区 `.skills/`），按 `SKILL.md` 加载即可。

### 2. 初始化或检查科研项目

内置 CLI 仅依赖 **Python 3.10+ 标准库**，默认只读/预览，绝不自动改 Git 分支、绝不覆盖已有文件：

```bash
SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/research-project-management"

# 预览将补齐的项目骨架与根文档模板（默认 dry-run）
python3 "$SKILL_DIR/scripts/manage.py" --root "$PWD" init

# 仅补齐缺失目录与根文档模板（已有文件一律跳过，绝不覆盖）
python3 "$SKILL_DIR/scripts/manage.py" --root "$PWD" init --write

# 只读检查目录结构、study.json、本地链接与 Git 卫生状态
python3 "$SKILL_DIR/scripts/manage.py" --root "$PWD" check
```

### 3. 直接在对话中调用 Agent

<details>
<summary><strong>💬 高频对话 Prompt 示例</strong>（点击展开）</summary>

**整理研究讨论（不触发实验流程）：**
> 使用 `$research-project-management`，把我们刚才关于上下文窗口长度的讨论整理到 `wiki/discussion/`，明确区分 agent 建议、已确认共识和未决分歧。

**发起新实验（触发 base 与分支/worktree 确认）：**
> 使用 `$research-project-management`，基于当前干净的 `main` 分支新建 `context-window` 实验，对比 4k 和 16k 上下文。创建前先给出 base commit、分支/worktree 策略和设计方案等我确认。

**检查结构并刷新 Wiki 索引：**
> 使用 `$research-project-management` 运行 `check`，更新 `wiki/index.md` 的生成区块，并在 `wiki/log.md` 追加本次维护记录。

**实验跑完后归档结果：**
> 使用 `$research-project-management` 将 `context-window` 的结果归档到 `docs/results.md` 和 `wiki/experiments/context-window.md`，标明完整分母、失败 seed 和原始输出路径。不要修改 `wiki/formal/`，也不要合并分支。

</details>

---

## 轻量 CLI

所有命令默认**只读或预览**并输出结构化 JSON。CLI 刻意**不提供**推进阶段、自动审批、启动训练、创建/合并分支或修改 `wiki/formal/` 的能力。

| 命令 | 默认模式 | 功能说明 |
| --- | --- | --- |
| `check` | 只读 | 检查目录结构、`study.json` schema、五篇阶段文档、本地 Markdown 链接（忽略代码块与行内代码）、Git 状态及误跟踪的 `outputs/`。 |
| `init [--write]` | `--dry-run` | 预览或补齐缺失的目录骨架与根文档模板（`AGENTS.md`、`PROGRESS.md`、`wiki/{index,log,project,AGENTS}.md`），**绝不覆盖已有文件**。 |
| `new-experiment NAME ... [--write]` | `--dry-run` | 校验 base 干净且 branch/HEAD/commit 一致后，原子生成 `experiments/NAME/`（`study.json`、五篇阶段文档、`configs/`、`outputs/`）。 |
| `wiki-index [--check \| --write]` | `--check` | 检查 `wiki/index.md` 是否过期（过期返回非零）；`--write` 仅替换 `<!-- research-project-management:index:start/end -->` 标记区，完整保留人工正文。 |

<details>
<summary><strong>🧪 运行单元测试</strong></summary>

```bash
python3 -m unittest discover -s tests -v
LC_ALL=C python3 -m unittest discover -s tests -v
```

</details>

---

## 文档导航

- [SKILL.md](SKILL.md) — 技能主说明、决策边界与 CLI 约定
- [references/experiment-lifecycle.md](references/experiment-lifecycle.md) — 五阶段交付、回退迭代规则、确认卡格式与审批记录
- [references/project-workflow.md](references/project-workflow.md) — Base 分支/worktree 策略、`study.json` 字段与外部存储说明
- [references/wiki-workflow.md](references/wiki-workflow.md) — `discussion/`、`experiments/`、`formal/` 与四个根文档维护规范
- [README.md](README.md) — English Documentation
