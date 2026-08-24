# Profile: frontend — 前端领域适配层

> 当 **router 最终解析出 profile=frontend** 时生效（解析规则见 router.md §1 两阶段，不是简单看 `.workflow-profile`）。**本文件只提供"领域值"，不改变 SKILL.md + references 的任何治理流程。冲突点一律以骨架为准。**
>
> 用法：执行 devops-workflow 的任一阶段/命令时，正常读取对应的 pristine `references/` 文件跑治理骨架，同时按下方**替换表**把后端词/命令即时翻译成前端；产出物结构不同的少数环节改读 `overrides/frontend/`（见 §3）。

## 1. 术语 / 命令替换表（读任何 references 文件时即时套用）

| references 中的后端原文 | 前端替换为 |
|---|---|
| 模块 / 业务域 / 影响模块 | 功能 / 页面模块 / 涉及页面 |
| 需求 ID `{域}/{需求名}` | 组织沿用**需求/里程碑**模型（**不引入 fe 的 pipeline 目录**）；`{域}` 取页面域或分支名 |
| Controller / Action / Service（代码入口） | 组件(.vue) / composable / 请求层(Service/api) |
| Event / Listener / RPC / 跨模块调用（契约） | 路由(params/query) / 接口(path·入参·出参) / Pinia store(state) / emitter 事件(名·payload) |
| 架构文档 `docs/{模块}/*`、`docs/cross-module.md`（arch-analyzer 产出） | 路由表 / 组件树 / store 结构 / 现有相似页面（无预生成文档时代码直读，见 capability.md 架构链降级） |
| 验收基线：`.claude/rules/` 定义的**模块级单测** | 编码规范 skill(`fe-*`/`lc-*`，阻断式前置) + lint(改动文件 0 error) + 单测(新增核心纯函数)——**命令按项目 package scripts/包管理器解析，不写死 `npx`，见 router.md §8** |
| 语法 / 编译检查 | 类型检查（项目实际脚本：`pnpm type-check`/`nuxi typecheck`/`vue-tsc`/`tsc`，无新增报错） |
| DoD "写单测 + 模块级单测通过 + 语法/编译检查" | "lint 0 error + 有核心纯函数则单测通过 + 类型检查无新增报错"（命令见 §2 前端 DoD / router §8） |
| 复杂度信号：资金链路 / DB 迁移 / 并发一致性 | 支付订单前端链路 / 跨页面(多 views)状态 / 新页面完整链路(views+router+request+store) |
| 交付物 DDL / 队列 / API（summary） | 路由页面 / 消费接口 / 埋点（改读 overrides/frontend/summary.md） |
| `devops-discuss` skill（阶段1 讨论） | 有则调用；无则主流程做结构化需求分析 + 澄清点收集（阻塞性歧义用 AskUserQuestion 批量问清，非阻塞转未决项登记） |
| OMC agents（analyst/architect/planner/executor/code-reviewer/verifier/critic/team/ralph/writer） | 按 `overrides/frontend/capability.md` 的降级阶梯选执行者：**T1 具名 agent / T2 通用只读子代理 → 完整隔离；T3 无子代理 → 主线程可编码，但 CR/验收等待人工/外部审查、不声称隔离**（以 `capability.md` §1 为最终定义） |
| CLAUDE.md 架构规则 + `.claude/rules/` | 项目 CLAUDE.md + 编码规范 skill 声明的组件库/请求层/路由/样式/命名约定 |
| `git diff <默认分支>...HEAD -- {模块目录}`（CR 取变更范围） | **改用任务前基线生成任务专属 patch**；本任务新建的未跟踪文件审全文，任务前已存在的未跟踪文件只审相对基线差异（全文仅作上下文，见 §4 / router §5） |

> **替换只改"词与命令"，不改"流程与门"**：例如 stage-4.2-cr 的三态裁决门、修复者隔离、防卡死四步照原样执行，只是把 prompt 里的"模块级单测"读成"eslint+vitest"、"接口/Event 契约"读成"路由/store/事件契约"。

## 2. 前端 DoD（替换 references 中的"模块级单测 + 语法/编译检查"）

任务/修复完成的 DoD（**命令一律按项目包管理器/scripts 解析，不写死 `npx`，见 router.md §8**）：

1. lint 改动文件 0 error（`--fix` 后重查；机械修复白名单见 accept-checks.md，**编码阶段**可自动修）
2. 有**新增核心纯函数**（label 映射/格式化/枚举转换/校验/计算）→ 跑单测（vitest/jest 择项目实际）0 failed；无则跳过并标注
3. 类型检查（`pnpm type-check`/`nuxi typecheck`/`vue-tsc`/`tsc` 择项目实际脚本）无新增报错
4. mock 数据标注 `// TODO(api-sync): 待真实接口替换`（**P1-10：api-sync 命令未移植，该标记表示"待人工接口联调"，不是可执行命令**）

> 不测页面组件渲染/交互、请求层封装、路由/权限配置（这些交给 E2E）。

## 3. 结构覆盖索引（产出物结构不同，改读 overrides）

| 骨架环节（阶段/命令） | 治理照旧走 references | 产出物改读 |
|---|---|---|
| 阶段2 design 的 design-consensus 契约章节 | stage-2-design.md（分析→汇总→未决项→BLOCKED 判定不变） | `overrides/frontend/design-contract.md` |
| 阶段3 设计审核清单 | stage-3-review.md（清单门 + approve 铁律不变） | `overrides/frontend/design-contract.md` 的审核清单节 |
| 阶段4.1 复杂任务 plan | stage-4.1-plan.md（plan 门 + critic 校验 + 漂移同步 + approve 不变） | `overrides/frontend/plan-mini-lld.md` |
| 阶段5 验收检查项 | stage-5-accept.md（PENDING_ACCEPT 门 + 三态 + auto_accept_fix 不变） | `overrides/frontend/accept-checks.md` |
| `/devops-workflow summary` | commands/summary.md（只读 writer 产清单流程不变） | `overrides/frontend/summary.md` |

## 4. files_changed 功能边界（前端新增字段；采集时机见 router.md §5）

- **executor 编码返回后立即采集**（**不是**等到 DONE）：把该任务实际改动文件追加到 `progress.md` 该任务行下一行：`  files_changed: src/a.vue(M), src/api/b.ts(A)`（**Markdown 行，不引入 YAML**）。
- **CR 据此读取任务专属 patch**：本任务新建的未跟踪文件全文属于审查范围；任务前已存在的未跟踪文件只审相对基线差异、全文仅作上下文（不用 `git <默认分支>...HEAD`，同时绕过公司 CR 三点 diff 漏工作区的问题）。
- 任务 DONE 时**冻结**最终清单；需求全部 DONE 后汇总去重，作为**验收范围 / E2E 范围 / commit 分组**锚点。

## 5. 组织模型对齐（冲突取 devops）

- **沿用 devops 的"需求 → 里程碑"模型和 `.task/` 目录**，一个前端功能 = 一个 devops 需求（或大功能拆里程碑）。
- **不引入** fe-workflow 的 `docs/pipeline/{分支}/{功能}` 目录、不引入 `progress.yaml`。
- 状态权威源仍是 `progress.md`（Markdown），只在其中新增 `## overlay` / `## capability`、`files_changed:` 行、可选 `## E2E` 小节（见对应 override）。
- **里程碑不支持前后端混合（P1-3）**：profile 固化在**需求级** `## overlay`，一个需求的所有里程碑同一 profile。**跨前后端必须拆成两个关联需求（可用 followup 建关联），不能用 `#backend里程碑` + `#frontend里程碑` 表达。**

## 6. profile 激活（两层；解析优先级与固化见 router.md §1）

- **项目默认**：`{讨论根目录}.workflow-profile`（单行 `backend`/`frontend`）。
- **需求实际值**：`start` 创建需求后，把本需求实际 profile 固化进其 `progress.md` 的 `## overlay` 区；后续 `next/approve/status/rework/summary` 以**需求自己的值**为准 → 前后端混合单仓每个需求可用不同 profile。
- **自动探测仅 Vue/Nuxt（含基于 Vite 的 Vue）命中 frontend，Vite 单独不算信号**（`composer.json`/`pom.xml`/`go.mod` → backend）；**React/Svelte 当前不支持**，即使显式 `--profile=frontend` 也停止说明，待另做 framework variant；判不出则问用户，不猜。
