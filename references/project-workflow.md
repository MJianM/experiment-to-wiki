# 项目与代码工作区

## 统一 base

项目根目录提供可运行 base，默认分支通常为 main，已有项目遵循其现行分支命名。代码、Wiki、实验文档与配置纳入 Git；大数据、缓存和训练输出忽略。第三方代码通常放 third_party；不要为套用惯例而擅自改名。

项目级资料保持精简：根 AGENTS 提供核心约束与入口；实验 AGENTS 维护本地执行规则；Wiki AGENTS 维护文档规范。可复用 skill 负责流程，本地记录负责真实状态。目录里已有必要索引时就地复用，不另建中心数据库。

## 新实验的 base 确认

在选定新研究实验后，向用户提交一个具体选择：实验目的；base 分支、工作区绝对路径、完整 commit、干净状态；拟建开发分支；小改动用分支或大改动隔离 worktree 的理由。需要用户确认的是实际选择，不能先创建再补批。

检查 Git 和已有运行，避免在训练仍使用的代码工作区切换分支。复用工作区前确认没有其他未归档改动。base 或策略改变时重新确认，不把“通常用 main”当作本次授权。

CLI 的 new-experiment 仅创建实验文档。它要求 base HEAD 与确认提交一致且干净；参数中的 development 是后续将使用的位置，不表示目录已存在。取得确认后先预览并创建模板，再按实际授权建立分支/worktree，保留用户已有改动。用户选择了与轻量 CLI 不同的合法工作流程时，手动完成适配，不为工具限制更改用户已选 base。

## 实验目录

```text
experiments/
├── AGENTS.md
├── PROGRESS.md
├── _shared/                   # 仅在确有共享案例/资源时建立
└── <name>/
    ├── study.json             # 身份、base、开发分支/工作区
    ├── docs/                  # 五篇阶段文档和确认记录
    ├── configs/               # 实际配置或配置索引
    └── outputs/
        ├── runs/
        ├── evaluations/
        ├── validation/
        └── analysis/
```

study.json 的基本字段为 schema_version=1、name、historical_import、base(branch/commit/worktree)、development(branch/worktree)。family 等算法字段由项目选择。历史来源未知时可以标 null，并明确缺失原因，不填当前 base 冒充历史版本。

训练和评测工具属于项目，不纳入本技能。实验 worktree 可复用主目录数据和输出，但必须记录实际执行代码、配置、依赖与产物位置；不混用管理目录旧代码和开发工作区新声明。若训练产物存放在集群 scratch 或外部存储，应在 `configs/` 或 `outputs/runs/<run-id>/` 的索引/manifest 中记录真实外部路径与校验信息，不要将 `experiments/<name>` 目录本身设为 symlink。

## 归档、合并与清理

代码归档记录准确 commit、变更、复现命令和限制；保留未请求删除的分支/worktree。明确请求合并时再核对 base、分支差异、验证和工作区状态，完成具体合并；不要因为本技能默认阶段确认而重复索要已经明确授权的同一动作。

目录清理是独立任务，按用户指定范围执行。归档不自动删除原始结果或失败 seed，技能安装不授权迁移已有项目。临时工程验收产物可单独保存，但不要把验收成功率纳入正式研究统计。
