<div align="center">

<img src="assets/banner.svg" alt="Experiment-to-Wiki Banner" width="100%" />

<br />

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-38BDF8?style=flat-square)](SKILL.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B_stdlib-60A5FA?style=flat-square)](scripts/manage.py)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero-34D399?style=flat-square)](scripts/manage.py)
[![Workflow](https://img.shields.io/badge/Workflow-Human--Gated_5--Stage-A78BFA?style=flat-square)](references/experiment-lifecycle.md)
[![Storage](https://img.shields.io/badge/Storage-Git--Native_Markdown-F472B6?style=flat-square)](references/wiki-workflow.md)

<p>
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p>
  <a href="#why-experiment-to-wiki">Why</a> ·
  <a href="#workflow-at-a-glance">Workflow</a> ·
  <a href="#the-5-stage-experiment-lifecycle">5-Stage Lifecycle</a> ·
  <a href="#two-directories-two-reading-depths">Architecture</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#lightweight-cli">CLI</a>
</p>

</div>

---

> **Three months from now, when you reopen a research repo, can you still explain why you ran that experiment — and trace every number back to the exact commit, config, and seed?**

**Experiment-to-Wiki** (`research-project-management`) is a lightweight, Git-native **Agent Skill** for Codex, Claude Code, Antigravity, Cursor, and any `SKILL.md`-compatible coding agent. It keeps **execution artifacts & reproducibility details** inside `experiments/` while distilling **methods, evidence, and conclusions** into a structured `wiki/` — with strict human approval gates at every stage.

---

## Why Experiment-to-Wiki

You usually revisit an old experiment for one of two very different reasons:
- **When thinking about methods**, you want to know *what changed, why it worked, and under what conditions the claim holds*.
- **When reproducing a run**, you need the *exact commit, config, seed, budget, and per-case outputs*.

Shoving both into a single ever-growing doc forces readers to scroll past screens of logs just to find the original hypothesis. **Experiment-to-Wiki** is built around **keep it simple and efficient**: plain Markdown + Git, zero external orchestration servers, zero second state databases.

| Common AI-Assisted Research Pain | With Experiment-to-Wiki |
| --- | --- |
| *"Which commit actually produced Table 2?"* | Every experiment pins a clean **base branch + full commit hash + worktree** in `study.json` before design begins. |
| *Agent silently launches expensive training or rewrites final notes.* | **Strict human gates** between stages; `wiki/formal/` is never touched unless you explicitly ask. |
| *Failed runs get overwritten; denominators disappear.* | Raw configs, logs, and failed seeds stay untouched; reruns write to new subdirectories; tables require explicit denominators and exclusion rules. |
| *Heavyweight trackers that break or rot across clusters.* | **Plain files + stdlib-only Python CLI** (`init`, `check`, `new-experiment`, `wiki-index`) that works anywhere, including `LC_ALL=C` HPC nodes. |

---

## Workflow at a Glance

```mermaid
flowchart LR
    D["💬 wiki/discussion/<br/>Ideas, Debates & Open Questions"] -->|"Decide to invest compute"| G0{{"🔐 Confirm Clean Base<br/>& Branch / Worktree"}}
    G0 --> S1["① Design<br/>study.json + design.md"]
    S1 -->|"Human approves"| S2["② Code<br/>implementation.md"]
    S2 -->|"Approve matrix & budget"| S3["③ Run<br/>Train & Eval"]
    S3 -.->|"Bug found · Confirm rollback"| S2
    S3 -->|"Human approves"| S4["④ Code Archive<br/>code-archive.md"]
    S4 -->|"Human approves"| S5["⑤ Result Archive<br/>results.md"]
    S5 --> W["📊 wiki/experiments/<br/>Evidence-Linked Summary"]
    W -.->|"Explicit request only"| F["📘 wiki/formal/<br/>Formal Synthesis"]
```

### From a Question to a Conclusion

Suppose you are investigating: *"Does a longer context window improve long-horizon prediction?"*

| Moment | Where It Lives | What Future Readers Get |
| --- | --- | --- |
| **Forming a hypothesis** | `wiki/discussion/` | Why you suspect context is too short, alternative explanations, and unresolved disagreements (separating agent suggestions from researcher consensus). |
| **Running a controlled study** | `experiments/context-window/` | Controlled window lengths on one pinned base commit, with fixed metrics, seeds, compute budget, and stopping criteria. |
| **Reading the outcome** | `wiki/experiments/context-window.md` | A table with explicit counts & denominators showing which regimes support the claim and where evidence is missing, linked straight to raw outputs. |
| **Synthesizing across studies** | `wiki/formal/` | Created **only when you explicitly ask** to synthesize multiple discussions and experiments into a formal write-up with scope boundaries. |

---

## The 5-Stage Experiment Lifecycle

Each named experiment is tracked in `experiments/PROGRESS.md`. After finishing a stage, the agent marks it **Pending Confirmation** (`已完成待确认`) and presents a concise 4-item handoff (deliverables, verification & limits, unexecuted items, proposed next scope & budget).

| Stage | Core Question | Deliverables |
| --- | --- | --- |
| **① Design** | What observation would support or falsify the hypothesis? | `study.json` pinning base commit/branch/worktree; `docs/design.md` with controls, metrics, seeds, budget, and stopping rules |
| **② Code** | Does the implementation actually change the intended variable? | Runnable experiment branch/worktree, `docs/implementation.md`, diff summary, and authorized smoke checks |
| **③ Run** | What did the approved matrix actually produce? | Configs, logs, checkpoints, per-case outputs, plus explicit records of any failures or omissions |
| **④ Code Archive** | How do we recover and reproduce the exact code? | `docs/code-archive.md` with exact commit, branch/worktree, replay commands, and verification scope |
| **⑤ Result Archive** | How strong a claim does the data actually support? | `docs/results.md` with full stats, anomalies, exclusion rules, limits, and an evidence-linked `wiki/experiments/<name>.md` |

> [!IMPORTANT]
> **Hard Boundaries Kept by the Skill**
> - *"Tests passed"*, *"Training finished"*, or *"Draft next steps"* are **not** approvals for the next stage.
> - Inside an already-approved matrix and budget, training can proceed directly to evaluation without nagging per model — but extra seeds, retries over budget, or config changes require re-approval.
> - **Archiving never implies** `git merge`, `cherry-pick`, or deleting branches/worktrees. Those are always separate, explicit actions.
> - Ordinary coding, link fixes, or theory discussions **do not** trigger the 5-stage ceremony.

---

## Two Directories, Two Reading Depths

```text
experiments/                       # Execution & Reproducibility
├── AGENTS.md                      # Local execution rules & cluster/eval notes
├── PROGRESS.md                    # Manual stage authority across all studies
└── context-window/
    ├── study.json                 # Pinned base commit + dev branch/worktree
    ├── docs/                      # design, implementation, approvals, code-archive, results
    ├── configs/                   # Actual run configs or external-storage manifests
    └── outputs/                   # runs / evaluations / validation / analysis (gitignored)

wiki/                              # Cross-Experiment Knowledge
├── AGENTS.md                      # Local wiki rules & formal-doc boundary
├── project.md                     # Overall goals, confirmed plan vs. candidate ideas
├── index.md                       # Navigation entry (auto-updated managed block)
├── log.md                         # Timestamped maintenance log
├── discussion/                    # YYYYMMDD-topic.md — ideas, debates, open questions
├── experiments/                   # One summary page per experiment, linked to evidence
└── formal/                        # Explicit-only formal theory, results & synthesis
```

### Four Guiding Principles

1. **Keep details where they are produced.** Configs, logs, and per-case outputs live inside the experiment directory (and out of Git). Reruns write to new folders; failed runs are never erased.
2. **Make every claim auditable backwards.** Wiki pages state method diffs, applicability conditions, and metric definitions, linking directly to raw evidence so any suspicious number can be traced to its denominator.
3. **Give ideas of different maturity their own home.** `discussion/` welcomes conjectures and dissent; `experiments/` reports observations; `formal/` holds researcher-approved synthesis.
4. **Match maintenance cost to problem size.** State lives once in `PROGRESS.md`; indexes are generated from files. Fixing a typo takes one edit; only compute-worthy questions enter the 5-stage lifecycle.

---

## Quick Start

### 1. Install the Skill

Clone into your agent's skills directory (keeping the skill folder name `research-project-management`):

```bash
# Codex
git clone https://github.com/MJianM/experiment-to-wiki.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/research-project-management"
```

> [!TIP]
> **Using Claude Code, Antigravity, Cursor, or another `SKILL.md` agent?**
> Clone this repository into your client's skills folder (e.g., `~/.claude/skills/research-project-management` or your workspace `.skills/` directory) and reference `SKILL.md`.

### 2. Initialize or Check a Research Project

The bundled CLI requires **Python 3.10+ (stdlib only)** and never mutates Git branches, approvals, or existing files:

```bash
SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/research-project-management"

# Preview missing project skeleton files (dry-run by default)
python3 "$SKILL_DIR/scripts/manage.py" --root "$PWD" init

# Create only missing directories & root templates (never overwrites existing files)
python3 "$SKILL_DIR/scripts/manage.py" --root "$PWD" init --write

# Run read-only structural, schema, link, and Git hygiene checks
python3 "$SKILL_DIR/scripts/manage.py" --root "$PWD" check
```

### 3. Start Talking to Your Agent

<details>
<summary><strong>💬 Copy-pasteable Agent Prompt Examples</strong> (click to expand)</summary>

**Capture a research discussion without starting an experiment:**
> Use `$research-project-management` to summarize our discussion on context window length into `wiki/discussion/`, clearly separating agent suggestions, confirmed consensus, and open disagreements.

**Propose a new experiment (triggers base & branch/worktree confirmation):**
> Use `$research-project-management` to start a new experiment `context-window` comparing 4k vs. 16k context on our current clean `main` branch. Propose the base commit, branch/worktree strategy, and design plan before creating anything.

**Check structure & refresh the wiki index:**
> Use `$research-project-management` to run `check`, update the managed block in `wiki/index.md`, and append a real entry to `wiki/log.md`.

**Archive results after an approved run completes:**
> Use `$research-project-management` to archive the results of `context-window` into `docs/results.md` and `wiki/experiments/context-window.md` with full denominators, failed seeds, and raw output links. Do not touch `wiki/formal/` or merge branches.

</details>

---

## Lightweight CLI

All commands default to **read-only / preview** mode and output structured JSON. The CLI intentionally **cannot** approve stages, launch training, create Git branches, merge code, or edit `wiki/formal/`.

| Command | Default Mode | What It Does |
| --- | --- | --- |
| `check` | Read-only | Validates directory layout, `study.json` schema, 5 stage docs, Markdown links (ignoring code blocks/spans), Git status, and untracked `outputs/`. |
| `init [--write]` | `--dry-run` | Previews or creates missing skeleton directories & root templates (`AGENTS.md`, `PROGRESS.md`, `wiki/{index,log,project,AGENTS}.md`); **never overwrites** existing files. |
| `new-experiment NAME ... [--write]` | `--dry-run` | Verifies base worktree is clean and branch/HEAD/commit match, then atomically scaffolds `experiments/NAME/` (`study.json`, 5 stage docs, `configs/`, `outputs/`). |
| `wiki-index [--check \| --write]` | `--check` | Checks if `wiki/index.md` is stale (non-zero exit if outdated); `--write` updates only the `<!-- research-project-management:index:start/end -->` block, preserving all human prose. |

<details>
<summary><strong>🧪 Run Self-Tests</strong></summary>

```bash
python3 -m unittest discover -s tests -v
LC_ALL=C python3 -m unittest discover -s tests -v
```

</details>

---

## Documentation Map

- [SKILL.md](SKILL.md) — Core skill instructions, decision boundaries, and CLI contract
- [references/experiment-lifecycle.md](references/experiment-lifecycle.md) — 5-stage deliverables, rollback rules, handoff format, and approval logging
- [references/project-workflow.md](references/project-workflow.md) — Base branch/worktree strategy, `study.json` schema, and HPC/scratch storage notes
- [references/wiki-workflow.md](references/wiki-workflow.md) — `discussion/`, `experiments/`, `formal/`, and root document conventions
- [README.zh-CN.md](README.zh-CN.md) — 简体中文说明文档
