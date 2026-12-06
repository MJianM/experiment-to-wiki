# 项目约定

本项目采用 `research-project-management` 技能管理实验生命周期与 Wiki，核心约束如下：

- 统一 base 与代码工作区见当前仓库；大数据、缓存与 `experiments/*/outputs/` 不纳入 Git。
- 新实验设计前需先由用户确认干净的 base（分支、完整 commit、工作区）与开发策略。
- 实验按“设计 → 代码 → 运行 → 代码归档 → 结果归档”推进，每阶段交付后标“已完成待确认”，下一阶段需单独确认；归档不隐含合并或删除分支/worktree。
- 实验执行规则见 [experiments/AGENTS.md](experiments/AGENTS.md)，文档规则见 [wiki/AGENTS.md](wiki/AGENTS.md)。

## 本地特例与环境说明

待填写：训练/评测入口、数据路径、资源调度与指标统计口径。
