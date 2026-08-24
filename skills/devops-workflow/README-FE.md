# devops-workflow 前端使用说明

> 适用范围：Vue 3 / Nuxt 前端项目，包括基于 Vite 的 Vue 项目。
>
> 当前状态：前端适配 v1 已完成静态规则收敛，尚未进行真实项目干跑、提交和本机发布。

## 1. 这是什么

前端适配不是一套新的工作流，而是在公司 `devops-workflow` 五阶段治理骨架上增加 frontend profile：

```text
需求讨论 → 分析与设计 → 设计审核门 → 开发与逐任务审查 → 收尾验收 → COMPLETED
```

以下公司规则保持不变：

- `progress.md` 是唯一主状态源。
- 设计、复杂任务 plan、CR 裁决、验收问题裁决四类人工门仍由 `/devops-workflow approve` 驱动。
- 编码、审查、修复职责分离。
- 设计错误使用 `/devops-workflow rework` 回退，不在 CR 中偷偷改设计。
- 子代理返回后必须读取落盘报告、回写状态并给出下一步，不能静默结束。

frontend profile 只替换前端领域内容、验证命令、产出物和附加调度能力。

## 2. 支持范围

| 项目类型 | 结果 |
|---|---|
| Vue 3 | 支持 |
| Nuxt | 支持 |
| 基于 Vite 的 Vue | 支持 |
| 只有 Vite 信号 | 不自动判断为 frontend |
| React / Svelte | v1 不支持；显式指定 frontend 也会停止说明 |
| 前后端混合仓 | 支持按需求分别固化 profile；自动探测默认 backend |
| 一个需求内前后端混合里程碑 | 不支持；应拆成两个关联需求 |

## 3. 快速开始

### 3.1 新需求显式使用 frontend

```bash
/devops-workflow start 订单列表优化 --profile=frontend
```

需求创建后，实际 profile 会固化到该需求的 `progress.md`。后续直接使用标准命令：

```bash
/devops-workflow next
/devops-workflow approve
/devops-workflow status
```

### 3.2 设置项目默认 profile

```bash
/devops-workflow config --profile=frontend
```

该命令把项目默认写入：

```text
docs/discuss/.workflow-profile
```

项目默认只影响新需求，不覆盖已有需求固化的 profile。裸 `/devops-workflow config` 仍按公司规则初始化或补全 `.workflow-config`。

### 3.3 白天只做到设计

```bash
/devops-workflow start 订单列表优化 --profile=frontend --until=design
```

工作流正常走到阶段3设计审核。执行 `/devops-workflow approve` 后停止，不进入阶段4，并清除 `run-until`。当前只支持 `--until=design`。

### 3.4 夜间批量执行已审核需求

```bash
/devops-workflow --start
```

`--start` 是项目级批量命令，不是 `/devops-workflow start {需求名}` 的参数。它忽略当前活动指针，扫描所有符合条件的 frontend 需求或里程碑。

### 3.5 阶段5完成后运行 E2E

```bash
/devops-workflow e2e [需求ID[#里程碑]] [doc-path] [--yunxiao <ID>]
```

E2E 是独立附加命令，不是第6阶段，不改变公司五阶段主状态。

## 4. 命令速查

| 命令 | 前端行为 |
|---|---|
| `/devops-workflow start {需求名} --profile=frontend` | 创建 frontend 需求并固化 profile |
| `/devops-workflow next [需求ID[#里程碑]]` | 按当前主状态推进下一阶段或任务 |
| `/devops-workflow approve [需求ID[#里程碑]]` | 确认当前公司人工门 |
| `/devops-workflow status [需求ID[#里程碑]]` | 展示主状态，并附 profile、agent-tier、degradation |
| `/devops-workflow list` | 项目级列出未完成需求及 frontend 信息 |
| `/devops-workflow use [需求ID[#里程碑]]` | 设置活动上下文 |
| `/devops-workflow split ...` | 沿用公司里程碑拆分规则 |
| `/devops-workflow rework ...` | 沿用公司根因分层和依赖级联返工 |
| `/devops-workflow followup ...` | 继承父需求 profile，重新探测 capability |
| `/devops-workflow fix {问题} --profile=frontend` | 轻量修复；编码前记录基线，CR 只审本次 patch |
| `/devops-workflow summary ...` | 生成路由/页面、消费接口、埋点交付清单 |
| `/devops-workflow config --profile=frontend` | 写项目默认 frontend profile |
| `/devops-workflow --start` | 批量运行已审核 frontend 单元，不 commit |
| `/devops-workflow e2e ...` | 阶段5完成后运行独立 E2E |

## 5. profile 如何确定

命令先解析目标需求，再解析 profile，不能把这两步混在一起。

目标需求优先级：

```text
显式需求ID[#里程碑]
> docs/discuss/.workflow-active
> 唯一进行中需求等公司旧回退规则
```

profile 优先级：

```text
已有需求 progress.md 中的固化值
> 新建需求显式 --profile
> docs/discuss/.workflow-profile 项目默认
> start 自动探测
> 无法判断时询问用户
```

已有需求的显式 `--profile` 与固化值不一致时会停止，不会直接切换。项目级命令 `--start`、`list`、`config` 不受活动需求 profile 影响。

自动探测规则：

```text
仅 Vue/Nuxt 信号                     → frontend
仅 composer.json/pom.xml/go.mod      → backend
前后端信号并存                       → backend
```

## 6. 前端五阶段行为

| 阶段 | 公司治理骨架 | 前端替换内容 |
|---|---|---|
| 阶段1 讨论 | 原讨论和确认流程 | 页面、交互、接口、路由、状态等前端需求分析 |
| 阶段2 设计 | 原分析、汇总、未决项机制 | 路由、消费接口、Pinia store、组件事件、页面边界 |
| 阶段3 审核 | 原清单门和 approve 铁律 | 前端设计审核清单 |
| 阶段4 开发 | 原复杂度、plan、编码、CR、修复、复验闭环 | 前端 DoD、mini-LLD、任务专属 patch、files_changed |
| 阶段5 验收 | 原 verifier、三态裁决和修复循环 | Lint、类型检查、单测、前端契约一致性；DB 迁移为 N/A |
| summary | 原只读汇总流程 | 路由/页面、消费接口、埋点 |

E2E 不放进阶段5检查项。阶段5先独立完成，之后再按需执行 `/devops-workflow e2e`。

## 7. 前端 DoD 与验证命令

每个任务完成前至少检查：

1. 改动文件 lint 0 个新增 error。
2. 有新增核心纯函数时，执行项目已有 Vitest/Jest 测试；无则注明跳过。
3. 类型检查无新增报错。
4. mock 接口标记 `// TODO(api-sync): 待真实接口替换`。

验证命令按以下顺序解析：

```text
编码规范 Skill 明确的命令
> package.json scripts
> lockfile 对应包管理器执行项目本地工具
> 项目 AGENTS.md / CLAUDE.md
> 无工具时生成手工检查项并记录 degradation
```

不会为了验证临时下载依赖，也不写死裸 `npx`。

## 8. capability 降级

frontend 不要求项目必须具备 OMC 或 `.claude/rules` 才能启动，而是探测后按能力定档：

| 档位 | 编码 | CR/验收 | 隔离结论 |
|---|---|---|---|
| T1 | OMC 具名 executor | 具名只读 reviewer/verifier | 完整隔离 |
| T2 | 通用读写子代理 | 新上下文通用只读子代理 | 完整隔离 |
| T3 | 主线程 | 等待人工或外部审查 | 无上下文隔离，不允许主线程自审通过 |

agent、MCP、Playwright 等易变能力在每次相关命令或派发前重新探测。T3 等待外部审查时，`progress.md` 记录 `awaiting-review` 和 `expected-report`；报告回来后进入公司原 `PENDING_*_REVIEW` 与三态裁决流程。

## 9. files_changed 与脏工作区

前端 CR 不直接依赖 `git diff <默认分支>...HEAD`，而是在每个 executor 编码前保存任务范围基线：

```text
编码前保存 dirty 清单、内容基线和诊断基线
→ executor 编码
→ 生成“任务前基线 vs 当前内容”的任务专属 patch
→ 写入 files_changed
→ CR 只审任务专属 patch和相关未跟踪文件
→ DONE 时冻结最终 files_changed
```

本任务新建的未跟踪文件审全文；任务前已存在的未跟踪文件只审相对基线的差异，全文仅作上下文。

## 10. `--start` 批量规则

入批单元必须同时满足：

- `profile: frontend` 已固化。
- design-consensus 已包含 `## 设计确认: APPROVED`。
- 阶段4尚未开始、任务仍为 TODO。
- 不处于公司 BLOCKED。
- 没有既有 `failed` 或 `contaminated` 批处理标记。

执行规则：

- 严格串行执行单元的阶段4到阶段5。
- 外层调度器跨越普通 `next` 停顿，即使 `auto_advance=false` 也可批内继续。
- 公司 `auto_plan_check`、`auto_cr_minor`、`auto_accept_fix` 仍按原协议生效。
- 编码前的 `PENDING_PLAN_REVIEW` 可记录待办后继续无依赖、无文件重叠的其他单元。
- 编码后的 CR、验收或 T3 外部审查门立即停止整批。
- 失败但没有产品源码、测试或配置改动时，可以记录失败后继续；progress、`.task/` 报告和 start-report 不算产品污染。
- 失败留下产品改动时先做最小健康检查；出现新增诊断或无法证明健康时，标记 `contaminated` 并停止整批。
- 成功单元修改重叠文件后，重新验收受影响的前序已完成单元。
- 全程不执行 git 写操作、不 commit，提交由人工根据报告处理。

报告固定写入：

```text
docs/discuss/.start-report.md
```

报告包含执行结果、files_changed、人工门、失败和污染、重叠文件、后置复验、停止位置及 commit 建议。

## 11. E2E 规则

- 仅 frontend 且目标需求或里程碑阶段5已经完成时运行。
- `.spec.ts` 放入 Playwright 配置的 `testDir`；无配置时默认 `tests/e2e/specs/`。
- 截图、运行报告和手工清单放入 `.task/[milestones/{里程碑}/]e2e/`。
- Playwright 不可用时生成 `manual-checklist.md`，记录 `skipped`，不阻塞主流程。
- 显式传入 `--yunxiao` 但云效能力不可用时停止本次 E2E，不静默改用其他来源。
- E2E 只修测试代码；发现功能问题时使用 `fix` 或 `rework`，修复后重跑。

## 12. 主要产出物

```text
docs/discuss/
├── .workflow-active
├── .workflow-profile
├── .workflow-config
├── .start-report.md
└── {域}/{需求名}/
    ├── discussion.md
    └── .task/
        ├── progress.md
        ├── analysis/
        ├── design-consensus.md
        ├── dev-tasks.md
        ├── plans/
        ├── done/
        ├── review/
        ├── acceptance/
        ├── e2e/
        └── change-manifest.md
```

多里程碑需求的阶段产物按公司约定下沉到 `.task/milestones/{里程碑}/`。

## 13. v1 明确不包含

- 不自动拆分或提交 commit。
- 不支持 React/Svelte frontend variant。
- 不支持同一需求里程碑混合 backend/frontend。
- 不提供可执行的 api-sync 命令；`TODO(api-sync)` 仅表示待人工接口联调。
- 不修改公司主状态枚举，也不增加 E2E 第6阶段。

适配架构、公司文件边界和后续合并方式见[前端适配方案](./前端适配方案.md)。公司更新时先读取 [`updates.md`](./overrides/frontend/updates.md) 的 commit 锚点，再按 [`upstream-compatibility.md`](./overrides/frontend/upstream-compatibility.md) 定向复查变化，不需要全局通读。
