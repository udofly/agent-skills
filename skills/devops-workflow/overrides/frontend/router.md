# frontend overlay — router（前端统一接线）

> SKILL.md 的 `LC_FRONTEND_OVERLAY` Hook 命中后**先读本文件**。router 先解析最终 backend/frontend，再做“接线”：frontend 替代 preflight、拼接公司治理骨架与前端领域值、路由附加命令并规定 files_changed；backend 委托公司原流程。**router 不复制公司阶段全文，治理流程一律回到 `references/` 执行。**

## 0. 冲突优先级（最高原则）

- **公司治理不变量优先**：四道人工门、`approve` 铁律、三态裁决、编码/审查/修复隔离、防卡死四步、rework 根因级联、progress.md 状态机——一律以 `references/` 为准，router 与任何 override 都不得改写。
- **router 优先**：仅限领域术语、DoD/验证命令、产出物模板、附加命令（`e2e`/昼夜）、files_changed 采集时机。
- 二者冲突时，取公司治理。

## 1. 命令作用域 + 目标需求 + profile：分层解析（P0-1）

### 第零步：先按命令作用域分流（必须早于活动指针）

不是所有命令都有单一目标。**先分类，再决定是否读取 `.workflow-active`**，避免项目级命令被当前活动需求的 profile 劫持：

| 作用域 | 命令 | 目标/profile 处理 |
|---|---|---|
| **项目级（无目标）** | `--start`、`list`、`config [--profile=...]` | **忽略活动指针**。`--start` 扫描每个 `需求ID[#里程碑]` 的固化 profile；`list` 逐需求展示；`config --profile` 只改项目默认。`--start --profile=backend` 直接报“不支持 backend 批量”，不委托公司未知语法 |
| **聚合或目标级** | `status [需求ID[#里程碑]]` | 有显式目标就读目标；无显式目标但有活动指针就按公司规则展示活动目标；二者都无才聚合扫描全部需求 |
| **目标级** | `use/split/next/approve/rework/summary/e2e/followup` | 执行下方“目标 → profile”两阶段解析；`followup` 的目标是父需求 |
| **上下文级** | `fix`、`start {需求名}`、带 `--until` 的 `start/next` | `fix` 有活动需求时用其 profile，无活动时按 §3 规则；新建 `start` 直接从显式 profile/项目默认/探测解析，不套已有目标固化值 |

- 裸 `/devops-workflow config` 仍执行公司 `references/commands/config.md`；带 `--profile` 时额外执行本地项目默认写入口，二者互不覆盖。
- `--start` 是批量调度标志，正式语法为 `/devops-workflow --start`；不得把它解析成公司 `/devops-workflow start {需求名}`。

### 目标级命令：再做两阶段解析

**先解析“目标需求”，再解析该目标的 profile——两步分开，绝不混。**

#### 第一步：目标解析（沿用公司规则）
```
显式需求 ID[#里程碑] > 活动指针 {讨论根目录}.workflow-active > 公司旧回退（唯一进行中自动选中 / 多个列出 / 无则提示 start）
```
> 例：活动需求是 backend-A，执行 `status/e2e/summary B前端需求ID` → 目标是 **B**，读 B 的 profile；**绝不读 A 的**。

#### 第二步：profile 解析（基于第一步的目标）
```
已有目标的固化 profile（其 progress.md 「## overlay」）
> 新建需求时的显式 --profile
> 项目默认 {讨论根目录}.workflow-profile
> start 自动探测（见下混合仓规则）
> 都判不出 → 询问用户，不猜
```
- **已有需求的 `--profile` 与固化值不一致 → 直接停止并报告，不切换**（避免把做到一半的 backend 需求切成 frontend）；要切需用户显式确认。仅 `start`（新建）或尚未固化时 `--profile` 直接生效。

#### 解析时机
- `start`：尚无需求，靠 `--profile`/探测；**必须在公司 preflight 之前**（SKILL Hook 拦截）——只有 start 触发 preflight，不前置会被 blocking 终止。创建后把实际 profile 固化进该需求 progress.md `## overlay`。
- `next/approve/status/rework/summary/e2e`：先解析目标需求，再读其固化 profile；这些命令本就不触发 preflight，不涉及 blocking。

#### 自动探测规则（P0-2：混合仓默认 backend，护“backend 行为不变”）
```
仅 Vue/Nuxt 信号（含基于 Vite 的 Vue）        → frontend
仅后端信号（composer.json/pom.xml/go.mod）    → backend
两类信号同时存在（前后端混合仓，公司最常见）  → 默认 backend
```
- **混合仓只有显式 `--profile=frontend` 或项目默认 `.workflow-profile=frontend` 才进 frontend。**
- **Vite 不能单独当 frontend 信号**（React/Svelte 也用 Vite）；须是 Vue/Nuxt（含 Vite-based Vue）。
- **React/Svelte 等：暂不支持 frontend overlay**——即使显式 `--profile=frontend` 也**停止并说明**（当前模板是 Vue/Pinia/vue-tsc，无对应 framework variant）（P1-8）。

## 2. preflight 分流（P1 修复：frontend 用 capability 替代 blocking）

```
命中 backend  → 执行公司 references/protocols/preflight.md（含 rules-dir/omc-active blocking，行为不变）
命中 frontend → 跳过公司 preflight 的 blocking 项，改走 overrides/frontend/capability.md 探测降级
```

- frontend 下，公司 preflight 的 `rules-dir`(.claude/rules) 与 `omc-active`(OMC) **不再 blocking**，由 capability.md 探测定档、降级、留痕（唯一 blocking 是 profile 判不出）。`arch-docs` 探测保留并强化为降级说明。
- capability 分**稳定**（package scripts/架构来源，可持久化）与**易变**（agent-tier/MCP/Playwright/浏览器）两类：稳定项 `start` 探测后存量复用；**易变项每次相关命令/角色派发前重新探测**（跨会话 Claude↔Codex 环境会变，不能拿 start 的定档当永久事实）。progress.md 存的是"最近一次探测时间+结果"，非永久事实。细则见 `capability.md`。

## 3. 阶段执行接线（读 pristine 骨架 + 叠加领域值）

执行任一阶段时：**先读公司对应 `references/stages/*` 取治理骨架与流程，再按下表叠加前端领域值**。骨架里的门/状态/防卡死/隔离原样执行。

| 阶段/命令 | 治理骨架（照读，不改） | 叠加的前端领域值 |
|---|---|---|
| 阶段1 discuss | stage-1-discuss.md | 术语替换；`devops-discuss` 无则主流程结构化需求分析（见 profiles/frontend.md） |
| 阶段2 design | stage-2-design.md | 契约章节 + 复杂度标尺 → `design-contract.md`；术语/agent 降级替换 |
| 阶段3 审核门 | stage-3-review.md | 审核清单 → `design-contract.md` §2 |
| 阶段4 开发 | stage-4.0-dev.md | DoD/验证命令 → profiles/frontend.md §2；agent → capability tier；files_changed 采集 → §5 |
| 阶段4 plan 门 | stage-4.1-plan.md | LLD 模板 → `plan-mini-lld.md` |
| 阶段4 CR 门 | stage-4.2-cr.md | CR 范围 → 按 files_changed 读任务专属 patch + 未跟踪文件（新建全文 / 已存在仅差异，§5）；术语/agent 降级 |
| 阶段5 验收门 | stage-5-accept.md | 检查项 → `accept-checks.md`（删迁移）；agent → tier |
| summary | commands/summary.md | 交付物 → `summary.md`（路由/接口/埋点） |
| rework | commands/rework.md | 仅术语/DoD/agent 替换；根因级联**直接继承** |
| followup | commands/followup.md | 见下 P0-6 |
| fix | commands/fix.md | 见下 P1-1 |

- 每阶段/任务执行前，先跑 **Preamble**（`preamble.md`）。

**P0-6 followup 接线**：公司 followup 建的是标准 progress，没有 `## overlay`/`## capability`。frontend 下 router 必须补：
1. 新需求**默认继承父需求 profile**；显式 `--profile` 与父不同 → 要求用户确认。
2. 新需求创建后**重新探测 capability**（agent/MCP 可能已变，**不能直接复制父需求 capability**），写入其 `## overlay` + `## capability`。

**P1-1 fix 接线**：公司 fix 用三点 diff 且无 progress/files_changed。frontend 下：
1. fix 开始前**记录目标文件基线**（dirty 清单 + 内容 hash）；CR 比对 fix 前后 patch，只审本次改动。
2. 目标文件执行前已 dirty、无法可靠区分本次改动时 → **停止 fix，建议转完整需求流程**。
3. 无活动需求、无 `.workflow-profile` 时，Vue 项目的 fix **不自动进 frontend**，需显式 `--profile=frontend`。

## 4. 前端专属命令（router 新定义，pristine index.md 无此语法）

### `--profile=<backend|frontend>`
任意子命令可带；优先级见 §1。**但需求一旦创建、profile 已固化进其 progress.md，就不允许被后续 `--profile` 直接改写**——显式值与已固化值不一致时**停止并报告**（避免把做到一半的 backend 需求切成 frontend），需用户显式确认后才切换。仅 `start`（新建需求）或尚未固化时，`--profile` 直接生效。

### `/devops-workflow e2e [需求ID[#里程碑]] [doc-path] [--yunxiao <ID>]`（P3 修复：独立命令，不扩主状态机）
- 仅 frontend 且目标需求/里程碑阶段5已通过 / 已 COMPLETED 时可运行。**不引入 `PENDING_E2E/E2E_DONE` 主状态**，不参与 `next` 五阶段派发。
- 执行细则见 `e2e.md`；结果写需求 progress.md 的 `## E2E` 小节；失败记 `failed` 提示人工，不改动五阶段状态。

### `--until=design`（白天只出设计；**当前仅开放 design**）
- 把 `run-until: design` 写进需求 progress.md `## overlay` 区（**持久化**）。之后 `next/approve` 由 router 检测该字段：阶段3 设计审核 approve 后**阻止 auto_advance 进阶段4**，流水线停并清 `run-until`。
- **P1-7**：`--until=<非 design>` → **直接报错停止，不写 run-until**；需求**已进阶段4/5** 再传 `--until=design` 也**拒绝**（避免留无效字段）。细则见 `command-daynight.md`。

### `--start`（夜间批量）：**v1 实现——只跑不 commit + 污染控制 + 重叠后置复验**
- 模型 = fe-workflow 的批调度思路：串行跑各单元 implement→verify，**不执行 git 写操作、不 commit**；早上人工按 start-report 提交。`--start` 不自动拆 commit，但必须保证后续验证不被失败残留污染。
- 选取（扫描单位 `需求ID[#里程碑]`）：固化 `profile: frontend` + design-consensus 含 `## 设计确认: APPROVED` + 阶段4未开始 + 非公司既有 BLOCKED + overlay 无失败/污染标记；按公司里程碑依赖序执行。
- **批内推进由 `--start` 外层调度器负责**：任务/阶段完成后的普通 `next` 停顿不受 `auto_advance=false` 限制；plan/CR/验收问题等人工门仍严格按公司 automation 配置决定是否停。**编码前**的 plan 门可记待办后继续其他独立单元；**编码后**的 CR/验收/T3 外部审查门必须停止整批，避免未确认源码污染后续全局验收；任何门都不擅自 approve。
- 批前重叠预检只警告；每单元跑前重探 capability。失败、污染隔离、重叠后置复验、T3 awaiting-review 与待人工门报告规则见 `command-daynight.md` §2；固定产出 `{讨论根目录}.start-report.md`。

### `/devops-workflow config --profile=<backend|frontend>`（P1-2：项目默认写入口）
- 只写 `{讨论根目录}.workflow-profile`，**不碰公司 `.workflow-config` 格式**。
- `status`/`list` 展示时附带：需求 profile、agent-tier、degradation（便于混合仓排查）。

## 5. files_changed 采集时机（P2/CR 范围 修复：executor 返回后、CR 之前）

```
executor 编码【前】
→ 保存任务工作范围内的 dirty 文件清单 + 内容 hash/基线 + **lint/typecheck 诊断基线（fix 6：供 verifier 判"新增 vs 原有"错误）**（脏工作区必需）
executor 编码返回
→ 主流程读产出（防卡死第1步）
→ 对比基线 vs 当前内容 → 生成【任务专属 patch】（只含本任务实际改动）
→ 与 executor 完成报告交叉校验
→ 写 files_changed（写进 progress.md 该任务行下，见 profiles/frontend.md §4）
→ CR【只审任务专属 patch】+ 未跟踪文件（fix 7：**本任务新建**的未跟踪文件全文属审查范围；**任务前已存在**的未跟踪文件只审其相对基线的差异、全文仅作上下文）（不依赖 git <默认分支>...HEAD）
→ CR 门 / 修复 / 复验（治理照旧）
→ 任务 DONE 时冻结最终 files_changed
```

- **为什么要前基线（P0-4）**：脏工作区/多需求下，光记文件名不够——一个原本已 dirty 的文件可能被 executor 二次修改，只有"前基线 vs 后内容"的 diff 才能可靠隔离出本任务实际改动。
- 这样既解决"CR 需要 files_changed 但 DONE 才记录"的循环，又绕过公司 CR 用三点 diff 漏未提交文件的底座问题（记入兼容账本，不改公司文件）。

## 6. 执行者与隔离（P5/P6 修复：不伪装隔离、verifier 只读）

- agent 定档见 `capability.md`：T1 具名 OMC agent / T2 通用子代理（编码·审查·修复各新上下文）→ **完整隔离**；**T3 主线程可编码，但 CR/验收必须等待人工或外部审查，不得主线程自审后宣告通过、不声称"隔离保持"**。
- **verifier / CR 子代理永远只读**：只产问题清单，绝不 Edit 代码。Lint `--fix` 与白名单机械修复归**编码 DoD**（编码阶段主流程/executor 做）或**裁决后的独立修复 executor**，阶段5 验收环节 verifier 不得改码。

## 7. progress.md 的前端扩展小节（Markdown，不引入 YAML）

frontend 在公司 progress.md 上**追加**以下小节（不改公司原有结构、状态枚举）：

```markdown
## overlay
- profile: frontend
- run-until: {design | 空}
- awaiting-review: {CR | acceptance | 空}     # P0-8：T3 等待外部审查时填
- expected-report: {.task/[milestones/{里程碑}/]review/... | .../acceptance/... | 空}   # fix 5：多里程碑走 milestones/{里程碑}/
- batch-result: {failed | contaminated | revalidation-required | 空}   # --start 调度结果，不是公司主状态
- batch-reason: {失败/污染/待复验原因 | 空}

## capability
- probed-at: {ISO 时间}                        # P0-7：最近一次探测时间，非永久事实
- 稳定项：rules-source / arch-source（start 探测，存量复用）
- 易变项：agent-tier / MCP / e2e（每次相关命令前重探，此处仅记最近值）

## degradation（无则省略）
- {逐条}

## E2E（跑过 e2e 命令才有）
- {见 e2e.md}
```

任务级 `files_changed:` 追加在任务行下（见 profiles/frontend.md §4）。

**P0-8 T3 外部审查恢复协议**（不加公司主状态，只用上述 overlay 元数据）：
- 无子代理时 CR/验收派不出隔离审查者 → router 写 `awaiting-review: CR|acceptance` + `expected-report: {路径}`（**多里程碑用 `.task/milestones/{里程碑}/{review|acceptance}/`，与公司里程碑路径约定一致，fix 5**），提示用户"请外部审查并把结论按公司问题清单格式写入该文件"，**主线程不自审通过**。
- 用户提交外部报告后：router 读该报告 → 校验符合公司问题清单格式 → 回写**公司现有状态**（`PENDING_CR_REVIEW` / `PENDING_ACCEPT_REVIEW`）→ 展示三态裁决 → 等 `/devops-workflow approve`。
- `awaiting-review` 是"等待外部审查"，**不是业务 BLOCKED**，不可混标。

## 8. 验证命令解析（P8 修复：不写死 npx）

lint/test/type-check 命令解析顺序：编码规范 skill 明确命令 > `package.json` scripts > 由 lockfile 推断包管理器(pnpm/yarn/npm)后执行项目本地工具 > 项目 AGENTS.md/CLAUDE.md > 无则降级留痕。类型检查用项目实际脚本（`pnpm type-check`/`nuxi typecheck`/`vue-tsc`/`tsc`）。
