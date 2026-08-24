# frontend override — Preamble 每步前上下文注入

> profile=frontend 时，从 fe-workflow 移植的通用增强：每个阶段/任务开始前先注入结构化上下文，降低长会话漂移。**纯加法，不改骨架、不改状态机**；状态源仍是 devops 的 `progress.md`（Markdown，不引入 YAML）。后端 profile 不启用本文件（保持现状）。

## 每步执行前运行（结构化输出后再执行该步）

1. **读进度**（从 `progress.md`）：当前需求/里程碑、当前阶段/任务、前序阶段状态、同需求其他里程碑概览（名称+进度）、历史 decisions（本需求相关）。
2. **加载 Memory**（若环境支持）：搜 project 类型（本项目历史功能）+ feedback 类型（用户偏好），**最多 3 条**，避免上下文过载。
3. **加载前序产出摘要**（只取片段，不全文读大文件）：

   | 当前步骤 | 注入内容 |
   |---------|---------|
   | 阶段2 design | discussion 的需求背景 + 功能描述 |
   | 阶段4 implement | design-consensus 的改动文件清单 + 页面/组件设计 |
   | 阶段5 verify/accept | design-consensus 需求+设计摘要 + 本需求 files_changed |
   | e2e（独立命令） | 用户操作流程 + 路由/页面结构 + files_changed |

4. **输出格式**：

```
=== Preamble: {阶段/任务名} ===
需求：{需求ID}[#里程碑]（profile=frontend，agent-tier={T1|T2|T3}）
当前：阶段 {n} / 任务 {X.Y} [{复杂度}]
前序状态：{阶段2 ✅ 设计已 approve → 阶段4 进行中 …}
同需求其他里程碑：{如有}
关键决策：{decisions 摘录，如 "[design] 选方案B：新建组件"}
相关经验（Memory）：{如有，≤3}
前序产出要点：{片段}
===
```

## decisions 记录（Markdown，写入 progress.md 的 `## decisions` 小节）

时机（自动追加，带 阶段/任务 标注）：用户确认排除某场景 / 选定某方案 / mock 决策 / 跳过某步原因 / 跨里程碑执行顺序约定。格式：

```markdown
## decisions
- [阶段2/design] 与里程碑B 重叠改 CouponList.vue，约定 B 先做（YYYY-MM-DD HH:mm）
```

> Memory 写入：需求/里程碑全部完成时按功能粒度写一次（project：功能名/涉及页面/完成日期；feedback：关键反馈与偏好）；不写代码细节、文件路径等可从 git 查到的信息。
