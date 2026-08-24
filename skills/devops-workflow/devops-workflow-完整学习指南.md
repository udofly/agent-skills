# devops-workflow 完整学习与使用指南

> 本文把公司 `README.md`、`SKILL.md`、命令路由、preflight、automation 和 frontend profile 汇总成一篇学习文档。
>
> 适用版本：编辑仓库 `feature/lc-skill-local` 当前 frontend overlay v1。前端适配尚未真实项目干跑、提交和发布到运行仓库。

## 1. 一句话理解

`devops-workflow` 是一个由 `progress.md` 状态机驱动的需求开发流程：你主要使用 `start`、`next` 和 `approve`，工作流负责在需求讨论、设计、编码、代码审查和验收之间调度合适的执行者，并把每一步结果落盘。

最核心的操作模型：

```text
start 创建并讨论需求
→ next 分析和设计
→ approve 审核设计
→ next 逐任务开发、CR、修复和复验
→ next 收尾验收
→ COMPLETED
→ summary 生成交付清单
→ frontend 可选 e2e
```

如果过程中发现不是“小代码问题”，而是设计或需求本身有问题，使用 `rework` 回退，不能在 CR 中偷偷修改设计。

## 2. 必须先理解的四个概念

### 2.1 `progress.md` 是唯一主状态源

需求当前阶段、任务状态、里程碑进度和返工记录都以 `progress.md` 为准。聊天文本、子代理返回文本都不是最终状态。

每次状态变化都必须立即回写：

```text
执行者返回
→ 读取落盘产物
→ 回写 progress.md / dev-tasks.md
→ 输出结果摘要
→ 明确告诉用户下一步是 next 还是 approve
```

未回写状态时不能推进下一任务。

### 2.2 活动上下文

当前活动需求或里程碑保存在：

```text
docs/discuss/.workflow-active
```

建议先选一次：

```bash
/devops-workflow use order/2026-08-24-订单取消优化
```

之后可以直接执行：

```bash
/devops-workflow next
/devops-workflow approve
/devops-workflow status
```

目标解析优先级：

```text
显式需求ID[#里程碑]
> 活动指针 .workflow-active
> 唯一进行中需求等旧回退规则
```

显式指定其他需求只临时操作它，不会改变活动指针；需要持久切换时重新执行 `use`。

### 2.3 需求与里程碑

- 需求名：`{YYYY-MM-DD}-{简称}`。
- 需求 ID：`{域}/{需求名}`。
- 默认一个需求就是一个里程碑，不需要写 `#`。
- 大需求可以使用 `split` 拆成多个里程碑。
- 多里程碑目标写作：`需求ID#里程碑`。

示例：

```text
payment/2026-08-24-支付渠道重构#alipay
```

一个 frontend 需求的所有里程碑必须使用同一 profile。前后端不能混在同一需求的不同里程碑中，应拆成两个关联需求。

### 2.4 profile

profile 决定执行 backend 还是 frontend 领域规则：

```text
backend  → 公司原 devops 流程
frontend → 公司治理骨架 + 前端领域覆盖
```

项目默认值保存在：

```text
docs/discuss/.workflow-profile
```

需求创建后，实际 profile 会固化到自己的 `progress.md`。已有需求的固化值优先，后续不能通过一个不同的 `--profile` 直接切换。

profile 解析顺序：

```text
已有需求固化值
> 新建需求显式 --profile
> 项目默认 .workflow-profile
> start 自动探测
> 无法判断时询问用户
```

frontend v1 只支持 Vue 3、Nuxt 和基于 Vite 的 Vue。Vite 单独不能证明是 Vue；React/Svelte 暂不支持。前后端混合仓自动探测默认 backend，使用 frontend 时应显式指定或设置项目默认。

## 3. 五阶段主流程

```text
阶段1 需求讨论
   ↓
阶段2 分析与设计
   ↓
阶段3 设计审核门 ★ approve
   ↓
阶段4 开发与逐任务审查
   ↓
阶段5 收尾验收
   ↓
COMPLETED
```

| 阶段 | 入口 | 主要动作 | 主要产物 | 常见停止点 |
|---|---|---|---|---|
| 1 需求讨论 | `start` | 澄清目标、范围、影响和未决项 | `discussion.md` | 等待用户补充讨论 |
| 2 分析与设计 | `next` | 分析影响范围，汇总设计和任务拆分 | `analysis/`、`design-consensus.md`、`dev-tasks.md` | `PENDING_DESIGN_REVIEW` |
| 3 设计审核 | `approve` | 按清单确认设计完整性 | design-consensus 追加 APPROVED | 设计缺项时退回阶段2 |
| 4 开发与审查 | `next/approve` | 逐任务 plan、编码、CR、修复、复验 | `plans/`、`done/`、`review/` | plan 门、CR 门 |
| 5 收尾验收 | `next/approve` | 全局回归和契约一致性检查 | `acceptance/acceptance.md` | 验收问题门 |

阶段5零问题时直接进入 `COMPLETED`；存在问题时才进入 `PENDING_ACCEPT_REVIEW` 等待裁决。

## 4. 四类人工门

`approve` 根据当前状态自动判断在确认哪一道门：

| 当前状态 | 人工门 | 用户需要确认什么 |
|---|---|---|
| `PENDING_DESIGN_REVIEW` | 设计审核 | 需求、契约、任务和未决项是否完整 |
| `PENDING_PLAN_REVIEW` | 复杂任务 plan | 任务级实现计划是否可执行 |
| `PENDING_CR_REVIEW` | CR 裁决 | 每个问题是接受、拒绝还是调整改法 |
| `PENDING_ACCEPT_REVIEW` | 验收问题裁决 | 验收问题是否修复及如何修复 |

问题裁决使用三种结论：

- `ACCEPTED`：问题成立，按建议修复。
- `REJECTED`：不修改，必须说明理由。
- `MODIFIED`：问题成立，但调整修复方式。

只有显式输入 `/devops-workflow approve` 才算确认。口头说“可以”“没问题”“按这个做”都不等于 approve。

`MODIFIED` 如果改变了路由、接口、数据结构、事件等设计契约，必须同步回 `design-consensus.md`，避免设计与代码漂移。

## 5. 阶段4任务级闭环

每个任务先判断复杂度：

| 级别 | 典型特征 | 默认流程 |
|---|---|---|
| 简单 | 单范围、少量文件、无跨范围契约、小字段或配置修改 | 编码 → DoD → CR；开启 `simple_task_skip_cr` 时直接 DONE |
| 普通 | 常规业务逻辑调整 | 编码 → DoD → CR → 裁决 → 修复 → 复验 → DONE |
| 复杂 | 跨范围、核心链路、资金链路、复杂状态或设计未决 | plan → 确认 → 编码 → DoD → CR → 裁决 → 修复 → 复验 → DONE |

完整闭环：

```text
TODO
→ 复杂度判断
→ 复杂任务先生成 plan
→ PENDING_PLAN_REVIEW
→ approve
→ 编码
→ DoD
→ 只读 CR
→ PENDING_CR_REVIEW
→ 人工逐条裁决
→ approve
→ 独立 executor 只修改 ACCEPTED / MODIFIED 项
→ 复验
→ 回写 progress.md + dev-tasks.md
→ DONE
```

编码、CR、修复必须由不同上下文承担。CR 和 verifier 只产问题清单，不能直接修改代码。

## 6. 命令完整速查

### 6.1 公司标准命令

| 命令 | 作用 |
|---|---|
| `/devops-workflow use [需求ID][#里程碑]` | 设置或查看活动上下文 |
| `/devops-workflow start {需求名}` | 创建需求并进入阶段1讨论 |
| `/devops-workflow next [需求ID][#里程碑]` | 推进下一阶段或任务 |
| `/devops-workflow approve [需求ID][#里程碑]` | 确认当前人工门 |
| `/devops-workflow status [需求ID][#里程碑]` | 查看当前进度 |
| `/devops-workflow list` | 列出所有未完成需求 |
| `/devops-workflow split [需求ID] {里程碑列表}` | 把大需求拆成多个里程碑 |
| `/devops-workflow rework [需求ID][#里程碑]` | 按实现/设计/需求根因回退 |
| `/devops-workflow followup {已完成需求ID} [新需求名]` | 基于已完成需求创建后续需求 |
| `/devops-workflow summary [需求ID][#里程碑]` | 验收完成后生成交付清单 |
| `/devops-workflow fix {bug描述}` | 轻量修复，不走完整五阶段 |
| `/devops-workflow config` | 初始化或补全 `.workflow-config` |

### 6.2 frontend 扩展命令

| 命令 | 作用 |
|---|---|
| `/devops-workflow start {需求名} --profile=frontend` | 显式创建 frontend 需求 |
| `/devops-workflow config --profile=frontend` | 设置项目默认 frontend profile |
| `/devops-workflow start {需求名} --until=design` | 白天只做到设计审核通过 |
| `/devops-workflow --start` | 批量执行已审核 frontend 单元，只跑不 commit |
| `/devops-workflow e2e [需求ID[#里程碑]] [doc-path] [--yunxiao <ID>]` | 阶段5完成后运行独立 E2E |

`--start` 是项目级批量命令，不能写成 `/devops-workflow start --start`。

## 7. preflight：开始前会检查什么

### 7.1 backend

只有 `start` 执行公司 preflight：

| 检查 | 是否阻断 | 说明 |
|---|---:|---|
| `.claude/rules/` 存在 | 是 | 用于确定编码和测试规则 |
| OMC executor 等 agent 可用 | 是 | 公司流程依赖具名 agent |
| 架构文档存在 | 否 | 缺失时警告，仍可继续 |

blocking 项失败时不创建需求。`next/approve/status` 等其他命令不执行 preflight。

### 7.2 frontend

frontend 在公司 preflight 前进入 capability 探测，不要求 OMC 和 `.claude/rules` 必须存在：

```text
探测能力
→ 选择最佳可用档位
→ 记录 capability / degradation
→ 缺少可选依赖时降级继续
```

唯一必须停止的情况是 profile 无法确定。

## 8. automation 配置

配置文件：

```text
docs/discuss/.workflow-config
```

不存在时全部按保守手动模式执行。

| 配置 | 默认 | 开启后的行为 |
|---|---:|---|
| `auto_advance` | false | 阶段或任务完成后自动执行下一步，不等 `next` |
| `simple_task_skip_cr` | false | 简单任务编码和 DoD 后直接 DONE |
| `auto_cr_minor` | false | CR 零问题或全 MINOR 时自动确认；MAJOR 仍停门 |
| `auto_plan_check` | false | critic 检查 plan 必含项，齐全时自动确认 |
| `auto_accept_pass` | false | 验收零问题时直接完成；false 时也会完成，但保留确认输出 |
| `auto_accept_fix` | false | 验收实现问题自动修复并重验，超限或设计问题仍停门 |
| `auto_accept_fix_max` | 2 | 自动验收修复最大轮次 |
| `auto_summary` | false | COMPLETED 后自动生成 summary |

重要边界：

- `auto_advance` 只替代普通 `next`，不绕过人工门。
- 编码完成后必须先进入 CR，不能因为自动推进直接把任务标 DONE。
- `auto_plan_check` 只检查 plan 是否齐全，不代表方案正确性已被人工认可。
- `auto_accept_fix` 不处理设计级或需求级问题，这类问题必须使用 `rework`。

初始化配置：

```bash
/devops-workflow config
```

该命令只补缺失项，不覆盖已有配置值。

## 9. frontend 五阶段替换内容

frontend 不改变公司阶段，只替换领域内容：

| 阶段 | frontend 内容 |
|---|---|
| 讨论 | 页面、用户操作、路由、接口、状态和错误路径 |
| 设计 | 路由、消费接口、Pinia store、组件事件、页面边界 |
| 设计审核 | 前端需求覆盖、接口契约、组件选型、请求层、任务拆分 |
| 开发 | 前端 DoD、项目实际验证命令、任务专属 patch |
| 收尾验收 | Lint、类型检查、单测、前端契约一致性；DB 迁移 N/A |
| summary | 路由/页面、消费接口、埋点 |

E2E 不属于阶段5检查项。阶段5先独立完成，之后再执行 E2E。

## 10. frontend capability 档位

| 档位 | 编码 | CR/验收 | 隔离结论 |
|---|---|---|---|
| T1 | OMC 具名 executor | 具名只读 reviewer/verifier | 完整隔离 |
| T2 | 通用读写子代理 | 新上下文通用只读子代理 | 完整隔离 |
| T3 | 主线程编码 | 人工或外部审查 | 无上下文隔离 |

T3 不能由主线程自审后宣告通过。流程会记录：

```text
awaiting-review: CR | acceptance
expected-report: 外部报告路径
```

外部报告落盘后，再进入公司 `PENDING_CR_REVIEW` 或 `PENDING_ACCEPT_REVIEW`，继续三态裁决和 approve。

agent、MCP、Playwright 等易变能力会在相关命令或派发前重新探测，不能把需求创建时的能力结果当成永久事实。

## 11. frontend DoD 与验证命令

每个任务完成前检查：

1. 改动文件 lint 没有新增 error。
2. 有新增核心纯函数时执行项目已有 Vitest/Jest 测试；没有时注明跳过。
3. 类型检查没有新增报错。
4. mock 接口标注 `// TODO(api-sync): 待真实接口替换`。

验证命令解析顺序：

```text
编码规范 Skill 明确命令
> package.json scripts
> lockfile 对应包管理器执行项目本地工具
> 项目 AGENTS.md / CLAUDE.md
> 无工具时生成手工检查项并记录降级
```

不会为了验证临时下载依赖，也不会固定使用裸 `npx`。

## 12. files_changed 与脏工作区

公司 CR 使用默认分支到 HEAD 的 diff，可能遗漏未提交和未跟踪文件。frontend 使用任务前基线隔离本任务：

```text
executor 编码前
→ 保存任务范围 dirty 文件、内容和诊断基线
→ executor 编码
→ 生成“任务前基线 vs 当前内容”的任务专属 patch
→ 写 files_changed
→ CR 只审任务专属 patch及相关未跟踪文件
→ DONE 时冻结最终 files_changed
```

- 本任务新建的未跟踪文件审全文。
- 任务前已经存在的未跟踪文件只审相对基线差异，全文仅作为上下文。
- 任务专属 patch解决“谁改了什么”的归因，不代表失败代码不会污染后续全局验证。

## 13. 白天 `--until=design`

```bash
/devops-workflow start 订单列表优化 --profile=frontend --until=design
```

执行过程：

```text
阶段1讨论
→ 阶段2设计
→ 阶段3设计审核
→ approve
→ 停止，不进入阶段4
```

`run-until: design` 会持久化到 progress，因此即使中间跨多个会话，设计 approve 后仍能正确停止。当前只支持 `design`。

## 14. 夜间 `/devops-workflow --start`

入批条件：

- 固化 `profile: frontend`。
- design-consensus 已有 `## 设计确认: APPROVED`。
- 阶段4尚未开始、任务仍是 TODO。
- 不处于公司 BLOCKED。
- 没有既有 failed 或 contaminated 批处理标记。

执行规则：

- 作为项目级命令扫描全部需求，不受当前活动 backend 需求影响。
- 按依赖顺序严格串行执行阶段4到阶段5。
- 外层调度器跨普通 `next` 停顿，即使 `auto_advance=false` 也能批内继续。
- 公司 plan、CR、验收门仍按 automation 决定，不自动 approve。
- 编码前 `PENDING_PLAN_REVIEW` 可以记录待办后继续无依赖、无文件重叠的单元。
- 编码后的 CR、验收或 T3 外部审查门立即停止整批。
- 失败但没有产品代码、测试或配置改动时，记录失败后可以继续。
- 失败留下产品改动时执行最小健康检查；新增诊断或无法证明健康时标记 `contaminated` 并停止。
- 成功单元修改了前序单元的重叠文件时，重新执行前序验收。
- 不执行 git 写操作、不 commit。

报告位置：

```text
docs/discuss/.start-report.md
```

报告包含执行结果、人工门、失败和污染、重叠文件、后置复验、停止位置、files_changed 和 commit 建议。

## 15. E2E

命令：

```bash
/devops-workflow e2e [需求ID[#里程碑]] [doc-path] [--yunxiao <ID>]
```

前提：目标 frontend 需求或里程碑已经通过阶段5。

规则：

- E2E 是独立附加命令，不是第6阶段。
- 结果写入 progress 的 `## E2E`，不改变 `COMPLETED`。
- `.spec.ts` 放入 Playwright 配置的 `testDir`。
- 截图、运行报告和手工清单放入 `.task/[milestones/{里程碑}/]e2e/`。
- Playwright 不可用时生成 `manual-checklist.md`，记录 skipped，不阻塞主流程。
- 显式传 `--yunxiao` 但云效能力不可用时停止本次 E2E，不静默切换用例来源。
- E2E 只修测试代码；功能问题使用 `fix` 或 `rework`，修复后重跑。

## 16. fix、rework、followup 怎么选

| 场景 | 使用 |
|---|---|
| 小范围 bug，设计没问题，不需要完整五阶段 | `fix` |
| 当前任务实现错误，需要重新编码和 CR | `rework` 实现级 |
| design-consensus 错误，影响一个或多个任务 | `rework` 设计级 |
| 需求目标本身变化 | `rework` 需求级 |
| 已完成需求上追加新功能 | `followup` |

### fix

```bash
/devops-workflow fix 列表翻页后筛选条件丢失 --profile=frontend
```

frontend fix 编码前保存目标文件基线，CR 只审本次 patch。目标文件原本已 dirty 且无法可靠隔离时应停止 fix，转为完整需求流程。

### rework

```text
确认根因层级
→ 计算受影响任务和下游依赖
→ 给用户确认范围
→ 回退设计或任务状态
→ 重新设计/编码/CR/验收
```

未受影响的 DONE 任务保留。

### followup

```bash
/devops-workflow followup order/2026-08-24-订单取消优化 取消原因统计
```

frontend followup 默认继承父需求 profile，但重新探测 capability，不能直接复制父需求的 agent/MCP 环境结论。

## 17. summary 交付清单

backend summary 主要面向 DDL、Job/MQ 和 API。

frontend summary 生成：

- 路由和页面清单。
- 消费接口清单及 mock 状态。
- 埋点清单。
- 待人工接口联调和 E2E 待办。

建议在阶段5完成后执行：

```bash
/devops-workflow summary
```

启用 `auto_summary=true` 时会在 COMPLETED 后自动生成。

## 18. 主要产出物目录

```text
docs/discuss/
├── .workflow-active                 # 活动上下文
├── .workflow-profile                # frontend/backend 项目默认
├── .workflow-config                 # automation 配置
├── .start-report.md                 # frontend 批量报告
└── {域}/{需求名}/
    ├── discussion.md                # 阶段1讨论
    ├── docs/                        # 用户放置的需求参考材料
    └── .task/
        ├── progress.md              # 唯一主状态源
        ├── analysis/                # 阶段2分析
        ├── design-consensus.md      # 共识和契约设计
        ├── dev-tasks.md             # 任务拆分和依赖
        ├── plans/                   # 复杂任务 plan
        ├── done/                    # 任务完成报告
        ├── review/                  # CR 报告和人工裁决
        ├── rework/                  # 返工记录
        ├── acceptance/              # 阶段5验收报告
        ├── e2e/                     # frontend E2E 运行产物
        └── change-manifest.md       # summary 交付清单
```

多里程碑需求的阶段产物按公司约定放入：

```text
.task/milestones/{里程碑}/
```

## 19. 三个常用操作示例

### 19.1 普通 frontend 需求

```bash
/devops-workflow start 订单列表优化 --profile=frontend
/devops-workflow next
/devops-workflow approve
/devops-workflow next

# 如果停在 plan 或 CR 门，查看报告并裁决
/devops-workflow approve

# 重复 next/approve，直到任务全部 DONE
/devops-workflow next

# 阶段5通过后
/devops-workflow summary
/devops-workflow e2e
```

### 19.2 白天设计、晚上批量

白天：

```bash
/devops-workflow start 订单列表优化 --profile=frontend --until=design
/devops-workflow next
/devops-workflow approve
```

晚上：

```bash
/devops-workflow --start
```

第二天查看：

```text
docs/discuss/.start-report.md
```

### 19.3 多里程碑

```bash
/devops-workflow split payment/2026-08-24-支付渠道重构 alipay,wechat
/devops-workflow use payment/2026-08-24-支付渠道重构#alipay
/devops-workflow next
/devops-workflow approve

/devops-workflow use #wechat
/devops-workflow next
```

## 20. 常见误区

1. **把聊天中的“同意”当 approve**：必须显式执行 `/devops-workflow approve`。
2. **子代理返回后直接结束**：必须读取产物、回写状态并输出下一步。
3. **CR 发现设计错还直接修代码**：设计或需求问题应使用 `rework`。
4. **verifier 或 reviewer 直接改代码**：审查者必须只读，修复由独立 executor 完成。
5. **只看 Git commit diff 审查 frontend**：会漏工作区和未跟踪文件，应使用任务前基线 patch。
6. **把 Vite 直接当 Vue**：Vite 也可能是 React/Svelte，必须确认 Vue/Nuxt 信号。
7. **把 E2E 当阶段6**：E2E 是 COMPLETED 后的独立附加命令。
8. **把 `--start` 写成普通 start 参数**：正式批量语法是 `/devops-workflow --start`。
9. **认为 auto_advance 可以越过人工门**：它只替代普通 `next`。
10. **在同一需求里混合前后端里程碑**：必须拆成两个关联需求。
11. **认为 `TODO(api-sync)` 是命令**：它只是待人工接口联调标记。
12. **公司更新后全量通读**：先按 `updates.md` commit 锚点和兼容映射做增量检查。

## 21. 公司 devops 更新时怎么维护 frontend

维护入口：

- `overrides/frontend/updates.md`：上次兼容 commit 和时间更新日志。
- `overrides/frontend/upstream-compatibility.md`：公司文件到 frontend 文件的影响映射。

流程：

```text
fetch upstream/main
→ last_sync.commit..upstream/main 列 commit 和变化文件
→ 只读变化 diff
→ 按影响映射定向检查 frontend 文件
→ 合并公司更新
→ 定向适配
→ 验证
→ 写更新日志
→ 全部完成后推进 last_sync.commit
```

日期可以用来选择检查窗口，但 commit SHA 是最终防漏锚点。部分适配或存在未映射变化时不推进锚点。

## 22. 最终速记

只记住下面这些就能开始使用：

```text
progress.md 是唯一状态源
use 选择当前需求
start 创建并讨论
next 推进
approve 确认人工门
status 看进度
设计错用 rework
小 bug 用 fix
完成后 summary
frontend 阶段5后可 e2e
白天 --until=design
晚上 /devops-workflow --start
```

日常学习和使用以本文为主。需要了解 frontend 命令细节时看 `readme-fe.md`；需要维护适配架构和公司更新时看 `前端适配方案.md`；执行到具体阶段时再按 `SKILL.md` 索引读取对应 reference，不需要提前通读全部源文件。
