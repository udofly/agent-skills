# frontend overlay — 上游兼容映射

> 本地 frontend overlay 依赖公司 devops-workflow `references/*` 的若干语义点。公司更新后按本映射把“变化的公司文件”定向映射到 frontend 文件，避免全局通读。**时间/commit 更新记录和权威同步锚点见 `updates.md`**。只有 SKILL.md 的 `LC_FRONTEND_OVERLAY` Hook 是本地对公司文件的唯一修改，其余全是本地新增文件。

## 1. 兼容锚点

- 权威锚点：读取 `updates.md` frontmatter 的 `last_sync.commit`，不在本文件重复维护。
- 初始兼容基线：`5aa8035`（2026-08-19，PR #12）。
- 本地 overlay 分支：`feature/lc-skill-local`（**不推送公开 origin**；如需贡献另走审核后的 contrib 分支）。

## 2. overlay 依赖的公司 reference 语义点（更新后必查）

| 依赖点 | 位置 | 若公司改了会怎样 | 复查动作 |
|---|---|---|---|
| preflight 触发时机与 blocking 项 | `references/protocols/preflight.md` | Hook「先于 preflight」的前置假设失效 | 确认 SKILL Hook 仍在原 preflight 前；capability 仍能替代 rules-dir/omc-active |
| 状态枚举 | `references/protocols/templates.md` | 前端 `## overlay`/`## capability`/`files_changed` 扩展节可能冲突 | 确认公司未占用同名小节；overlay 仍是"追加"不是"改" |
| approve 标记 | `references/stages/stage-3-review.md`（`## 设计确认: APPROVED`）| `--start` 复用该标记失效 | 确认标记文本未变 |
| agent 返回协议（防卡死四步） | `references/stages/stage-4.0-dev.md` | files_changed 采集点（executor 返回后）挂靠失效 | 确认"读产出→回写→摘要→下一步"结构未变 |
| CR / 验收门与三态裁决 | `stage-4.2-cr.md` / `stage-5-accept.md` | 结构覆盖（design-contract/accept-checks）挂靠失效 | 确认门与三态裁决结构未变 |
| summary 流程 | `references/commands/summary.md` | summary override 挂靠失效 | 确认只读产清单流程未变 |
| 命令路由 | `references/commands/index.md` | `--profile`/`e2e`/`--start` 的 router 分流位置 | 确认命令解析入口未变 |

### 2.1 变化文件到 frontend 文件的定向映射

| 公司变化文件 | 优先复查的 frontend 文件 | 重点语义 |
|---|---|---|
| `SKILL.md` | `SKILL.md` Hook、`router.md` | Hook 是否仍早于 preflight；命令索引是否变化 |
| `references/protocols/preflight.md` | `router.md`、`capability.md` | backend blocking 与 frontend 降级分流 |
| `references/protocols/templates.md` | `router.md`、`profiles/frontend.md`、`e2e.md` | 状态枚举、progress 小节、里程碑路径 |
| `references/protocols/automation.md` | `command-daynight.md`、`accept-checks.md`、`router.md` | auto_advance、plan、CR、验收和 summary 自动化 |
| `references/protocols/conventions.md` | `router.md`、`preamble.md`、全部产物 override | 路径、编号、命名约定 |
| `references/commands/index.md` | `router.md`、`command-daynight.md`、`e2e.md` | 命令作用域、活动指针和状态派发 |
| `references/commands/config.md` | `router.md`、`command-daynight.md` | `.workflow-config` 与 `.workflow-profile` 分离 |
| `references/commands/fix.md` | `router.md`、`profiles/frontend.md` | fix 基线和任务专属 patch |
| `references/commands/followup.md` | `router.md`、`capability.md` | profile 继承与 capability 重探 |
| `references/commands/rework.md` | `router.md`、`profiles/frontend.md` | 根因分层、设计同步、级联范围 |
| `references/commands/summary.md` | `summary.md`、`router.md` | 只读汇总、触发时机和产物路径 |
| `references/stages/stage-1-discuss.md` | `profiles/frontend.md`、`preamble.md` | 讨论产物和上下文注入 |
| `references/stages/stage-2-design.md` | `design-contract.md`、`preamble.md` | 设计产物、未决项和汇总结构 |
| `references/stages/stage-3-review.md` | `design-contract.md`、`command-daynight.md` | APPROVED 标记与 `--until/--start` |
| `references/stages/stage-4.0-dev.md` | `router.md`、`profiles/frontend.md` | executor 返回、DoD、files_changed 时机 |
| `references/stages/stage-4.1-plan.md` | `plan-mini-lld.md`、`command-daynight.md` | plan 门和批处理停顿 |
| `references/stages/stage-4.2-cr.md` | `router.md`、`profiles/frontend.md`、`capability.md` | CR 范围、三态裁决、T3 恢复 |
| `references/stages/stage-5-accept.md` | `accept-checks.md`、`e2e.md`、`command-daynight.md` | 验收门、COMPLETED、E2E 前置、批量污染 |
| 新增、重命名或未映射文件 | `router.md` 起步，必要时扩大 | 先记入 `updates.md` 待处理区，不得直接判无影响 |

## 3. 已知公司底座问题（不修，前端层绕过或觉察）

> 这些是 devops-workflow 自身的问题，**本地不通过改 `references/*` 修复**（保持 pristine + 干净合并）。合并公司更新时，若这些点有变化，是公司在修自己的问题，**不要当成本地回归**。

- CR 用 `git diff <默认分支>...HEAD`，可能漏 executor 未提交/未跟踪文件 → 前端已用 files_changed + 读工作区改动全文绕过（router §5）。
- `BLOCKED` 使用与 templates 状态枚举不完全一致。
- 阶段5"四道人工门"表述 vs 零问题直接 COMPLETED 行为（第四道门条件触发）。
- 两级/三级复杂度、done 报告命名（`{模块}.md` vs `{模块}-{X.Y}.md`）少量不一致。

## 4. 增量检查与合并策略

- 先 fetch、不先 merge；从 `updates.md` 的 `last_sync.commit` 到 `upstream/main` 列 commit 和 `--name-status`。
- 用户要求按日期复查时，用 `git rev-list -1 --before=<日期> upstream/main` 折算起点；正式推进前仍用原锚点补做防漏检查。
- 只读发生变化的公司 diff，再按 §2.1 定向读取对应 frontend 文件；没有变化的 reference 不重读。
- 完成归因和适配计划后，再把 `upstream/main` 合并到 `feature/lc-skill-local`；`references/*` 原则上直接接受公司版本。
- 合并后：① 检查本地相对上游在 `references/*` 无额外改动；② 确认 SKILL Hook 仍在原 preflight 之前且标记完整；③ 按映射定向修改 frontend 文件；④ 追加 `updates.md` 更新记录；⑤ 全部处理完才推进 `last_sync`。
- 可启用 `git rerere` 复用 SKILL.md Hook 区的重复冲突解决。
- `feature/lc-skill-local` 已解除公开 `origin` 分支跟踪；overlay 只留本地，公司更新仅显式合并 `upstream/main`（如需备份另配私有 remote）。
