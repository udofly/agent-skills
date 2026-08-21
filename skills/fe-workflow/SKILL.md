---
name: fe-workflow
description: 前端项目功能开发流水线总控。串联需求分析→技术设计(含自审)→编码→验证(Lint/Test/QA+CR)→E2E 的完整流程，流水线按分支归档（docs/pipeline/{分支名}/{流水线名}/），一个分支可有多条流水线，一条流水线可容纳多个功能（多份需求+设计，汇总报告），支持从任意步骤开始、断点恢复、--until 只出设计、--start 批量执行已审核功能（适合白天出设计晚上跑）。当用户说 "fe-workflow"、"开始流水线"、"完整开发"、"前端开发流程"、"走流程"、"pipeline" 时触发。
---

# FE Workflow — 前端功能开发流水线（总控）

串联完整的前端功能开发流程，每步完成后等待确认再进入下一步。
**流水线不执行任何 git 操作（commit/push/PR），仅做分析和代码生成**，只在功能完成时输出 files_changed 分组 + 建议 commit message，由用户自行提交。

本文件是总控路由 + 硬性规则；各步骤的执行细节按需读取 `references/`（见末尾索引）。**执行某步骤/子命令前必须先读对应 reference 文件**，凭记忆执行易漏步。

## 核心模型：流水线按分支归档，一个分支下可有多条流水线

- **分支目录**：`docs/pipeline/{branch-name}/`，branch-name 取当前分支名去 `feature/` 前缀。一个分支的所有流水线都必须创建在该分支目录下
- **流水线**：分支目录下的子文件夹，一个分支可有多条（如主功能一条、顺路的独立需求另开一条）
- **功能（feature）对齐需求**：流水线内每个功能一份独立的「需求+设计」文档 `spec-{n}-{feat-name}.md`，编号自动递增
- **汇总报告**：verify-report.md / e2e-report.md 每条流水线各一份，**按功能分章节**，更新时只覆盖对应功能的章节

```
docs/pipeline/{branch-name}/          ← 分支目录（分支名去 feature/ 前缀）
├── {pipeline-name-1}/                ← 流水线目录（一个分支可有多条）
│   ├── progress.yaml                 ← 状态权威源（features 数组 + tasks 清单）
│   ├── spec-1-coupon-list.md         ← 需求+设计合一，每功能一份
│   ├── spec-2-coupon-export.md
│   ├── dev-tasks-1-coupon-list.md    ← 任务清单（每功能一份，与 spec 同编号；full 由 design 产出，lite 由 requirement 产出）
│   ├── dev-tasks-2-coupon-export.md
│   ├── verify-report.md              ← 汇总一份，按功能分章节
│   ├── e2e-report.md
│   └── start-report.md               ← 批量执行总结（--start 产出）
└── {pipeline-name-2}/
```

**需求与设计合并产出一份 spec**：requirement 写「基本信息 + 一、需求」，design 在同一文件追加「二、设计 + 自审修订」。full 模式下这两步**连续执行、中间不暂停**，design 完成后展示合并摘要，**只审核一次**。

**每步暂停时的交互格式**：

```
是否继续 Step N（步骤名）？
  y — 继续
  s — 跳过此步骤
```

## Input

`/fe-workflow [pipeline-name] [--feat=<id|name>] [--from=<step>] [--until=<step>] [--mode=full|lite] [--auto] [--start] [需求描述]`

- `pipeline-name`: 流水线名称（可选）。用户显式指定优先；不指定则默认取分支名（去 `feature/` 前缀）
- `--feat=<id|name>`: 定位流水线内的某个功能，用于恢复/重跑
- `--from=<step>`: 从指定步骤开始（自动断点恢复时不需要）
- `--until=<step>`: 执行到指定步骤（含人工审核）后结束。典型用法 `--until=design`：白天只出需求+设计，审核通过置 `design_approved: true` 结束
- `--mode=full|lite`: 流水线模式（默认按需求类型自动建议，按功能各自记录）
- `--auto`: 单功能全自动，跳过所有中间确认（门控自动决策）
- `--start`: 批量执行流水线内所有已审核设计（`design_approved: true`）且未实现的功能，严格串行，产出 start-report.md

可用步骤：`requirement` → `design` → `implement` → `verify` → `e2e`

**独立子命令**（不占用流水线步骤）：

- `/fe-workflow api-sync [模块]` — 真实接口就绪后替换 mock
- `/fe-workflow release` — 发布后文档收尾
- `/fe-workflow pr` — CR 结论汇总 + 按功能 commit 引导 + PR 创建（仅在用户明确要求时执行 git 操作）
- `/fe-workflow rework [--feat=<id|name>] [--to=<step>]` — 回退指定功能到某步骤重做（清除该步及之后的进度状态）
- `/fe-workflow summary [--feat=<id|name>]` — 输出前端交付清单（路由/页面清单 + 消费接口清单 + 埋点清单）
- `/fe-workflow followup [--feat=<id|name>] <新需求描述>` — 在已完成功能基础上追加新需求，自动继承已有路由/接口/store 上下文

**独立步骤入口**（不依赖流水线，可对未走流水线的代码/页面直接执行）：

- `/fe-workflow verify` — 独立验证当前分支改动，范围兜底 `git diff --name-only master`
- `/fe-workflow e2e [doc-path] [--yunxiao <目录ID|用例ID>]` — 独立跑 E2E（模式 B 文档驱动 / 模式 C 云效用例驱动，适合存量页面）

**流水线模式（按功能独立选择）**

| 模式 | 适用场景 | 执行步骤 |
|------|---------|---------|
| **full** | 新功能（需要新页面/新路由） | 全部 5 步 |
| **lite** | 功能扩展/Bug修复/小改动 | requirement → implement → verify（design/e2e 跳过）|

## 步骤总览

```
1 requirement → 2 design(含自审) → [需求+设计合并审核] → 3 implement → 4 verify → [有问题才暂停] → 5 e2e
   (需求分析)     (连续执行不暂停)                          (编码规范      (Lint/Test/QA+CR
                                                            skill 前置)     四合一)
```

| 步骤 | 要点 | 权限 |
|------|------|------|
| 1 requirement | 结构化需求写入 spec，建议 full/lite 模式；写 spec 前**澄清点收集**：阻塞性歧义（影响方向/流程/数据结构）批量问清，非阻塞性转未决项登记 | 写 spec |
| 2 design | 设计+自审+跨功能文件冲突预检；设计含**未决项登记表**（待确认/TODO 集中成表、每条有处置）；自审后产出 **dev-tasks-{n}-{feat-name}.md**（X.Y 任务清单，含复杂度/工作范围/DoD，每功能一份）；审核通过置 `design_approved: true` | 写 spec + dev-tasks 文件，只设计不写码 |
| 3 implement | **编码规范 skill 前置调用（阻断）**；**按本功能 dev-tasks 文件逐任务推进**：简单→DoD 通过即 DONE（跳过 CR），普通/复杂→DoD + 独立子代理 CR 门控（C 类三态裁决 + 独立修复子代理）；complex 任务编码前先产出 **mini-LLD** 并经确认；全部完成后回写 files_changed | 读写代码 |
| 4 verify | Lint（白名单自动修复）→ Test（核心函数单测）→ **QA+CR（独立子代理，只读 diff+spec，只产问题清单不改码）**；零阻塞问题自动通过，有 C 类问题暂停等用户**逐条三态裁决（ACCEPTED/REJECTED/MODIFIED）并 `approve`** 后由**独立修复子代理**修复已采纳项；裁决为 MODIFIED 且涉及接口/store/emitter/路由时**同步回写 spec 设计漂移防护** | 见左 |
| 5 e2e | 三种驱动模式（A spec / B 现有文档 / C 云效用例），失败自动修复后仍失败则暂停提示 | 写测试+截图 |

**verify 内置 CR 的隔离规则**：QA+CR 环节必须派独立子代理（全新上下文），编码与审查不共享上下文，禁止同上下文自审；子代理返回后主流程必须读其产出清单 → 回写 progress.yaml → 输出摘要和下一步提示，不得静默结束。

## 配置（config.yaml，可选）

`docs/pipeline/config.yaml`（项目级，所有流水线共享），不存在则全部走默认：

```yaml
coding_standard_skill:      # 项目编码规范 skill 名（优先级最高，见下方映射表）
e2e_testcase_repo:          # E2E 模式C：云效测试用例库 ID（不配置则仅 A/B 模式）
e2e_testcase_directory:     # E2E 模式C：用例目录 ID
auto_fix_rounds: 2          # --auto/--start 下 verify・e2e 失败自动修复轮数
```

## 项目约定

- **branch-name（硬性）**：分支名去 `feature/` 前缀直接使用，不自行起名；在 master/main/develop 上未指定名称则询问用户并建议先开功能分支
- **目录规则（硬性）**：流水线一律两级结构 `docs/pipeline/{branch-name}/{pipeline-name}/`，禁止在 `docs/pipeline/` 一级直建
- **编码规范前置（强制·阻断）**：implement 前必须通过 Skill tool 实际调用项目编码规范 skill，**调用返回前禁止编写任何业务代码**。解析顺序：config.yaml 的 `coding_standard_skill` > 项目 CLAUDE.md 声明 > 按项目特征自动匹配：

| 项目类型 | 规范 skill（语义名） |
|---------|-----------|
| 后台管理（如 backend-kejinshou） | `backend-page`（组件 API 另见 `kr36-ui-guide`） |
| 其他前端项目 | 在项目 CLAUDE.md 或 config.yaml 登记（推荐把规范 skill 放项目仓库 `.claude/skills/`，clone 即用）；未登记则提示用户补充，不得凭猜测编码 |

  **前缀兼容**：同一规范 skill 在不同环境的前缀不同（公司仓库 `fe-*`、本地 `lc-*`、项目内可能无前缀）。自动匹配时以**语义名**在当前可用 skill 列表中定位（如 `backend-page` 可命中 `fe-backend-page` 或 `lc-backend-page`），唯一命中即调用；零命中或多个命中 → 提示用户在 config.yaml/CLAUDE.md 登记确切名称，不得凭空调用列表中不存在的 skill 名

- **接口获取**：项目配置了 Apifox MCP 时优先取真实接口定义；否则走 mock 并在代码中标注，接口就绪后 `/fe-workflow api-sync` 替换
- **验收基线**：Lint/Test 按项目 package.json scripts 实际存在的命令执行（缺失时降级或跳过并说明），不硬编码命令

## Guardrails（硬性规则）

- **编码阶段必须通过 Skill tool 实际调用编码规范 skill**，每次编码都必须产生一次 Skill tool call，不可凭记忆替代；`--auto`/`--start` 同样不可跳过
- **流水线全程不执行任何 git 操作**；跳过的步骤标 `skipped` 而非 `done`
- **progress.yaml 是状态权威源**，每步前后更新（含 in-progress 中间态）；implement 完成必须回写 `files_changed`——它是功能间代码边界，verify/e2e 分析范围与 commit 分组都依赖它
- **写文档步骤（requirement/design）多功能可并行推进；写代码步骤（implement 及之后）同一时刻只允许一个功能**，冲突时提示先完成或标 blocked
- **`--start` 只执行 `design_approved: true` 的功能**（未经审核的设计不得夜间自动编码），严格串行——一个功能完整跑完 implement→verify→e2e 再开始下一个；单功能失败标 `blocked` 记原因，继续下一个，不中断整批
- **design 完成必须做跨功能文件冲突预检**：重叠文件标明执行顺序并记入 decisions
- **implement 的 CR 门控按任务复杂度分流**：simple 任务 DoD 通过后直接 DONE（跳过 CR）；normal/complex 任务 DoD 后必须派独立子代理 CR 门控（全新上下文，只产 A/B/C 清单，C 类逐条三态裁决后由独立修复子代理修复）；complex 任务编码前必须产出 mini-LLD（四项必含，见 stage-3）并经确认，未确认不得编码
- **verify 的 QA+CR 必须派独立子代理**（全新上下文只读），C 类问题经用户逐条三态裁决（ACCEPTED/REJECTED/MODIFIED）并显式 `approve` 后，已采纳项由**另一个全新上下文的修复子代理**执行修复，主流程负责复验与回写——审查、修复、编码三个上下文互相隔离；子代理返回 ≠ 流程推进（读产物 → 回写 → 提示下一步）
- **人工确认只认显式确认词，绝不推断确认意图**：设计审核与 C 类裁决锁定只认 `approve`；complex 任务 mini-LLD 确认只认 `y` 或 `approve`。用户的讨论、补充要求、确认某个细节、甚至"没问题"，一律视为反馈——据此调整产出后重新等待确认（`--auto`/`--start` 的自动决策路径除外）
- **未决项不许悬空**：设计中所有"待确认/TODO"必须登记进 spec「未决项登记」表且每条有处置方式（待定 / mock 占位 / 上线前确认），不得散落正文默默漏进编码——mock TODO 标记只覆盖接口未就绪，覆盖不了交互未定与字段语义待确认；lite 模式登记表位于「一、需求」末尾
- **阻塞性歧义先问后写**：requirement 阶段发现影响需求方向/核心流程/数据结构的不明确点，必须在写 spec 前用 AskUserQuestion 一次性批量问清（≤4 个），不得自行推断（`--auto`/`--start` 不询问，转未决项登记并标注；歧义多到无法判断方向则标 blocked）
- **任务清单每功能一份**（`dev-tasks-{n}-{feat-name}.md`，与 spec 同编号）：full 模式由 design 产出，lite 模式由 requirement 产出精简清单（通常 1 个任务）——implement 的逐任务推进对两种模式统一适用
- **设计漂移防护**：CR 裁决为 MODIFIED 的修复若影响接口路径/Pinia store 结构/emitter 事件/路由参数/关键枚举，必须同步回写 spec「二、设计」对应章节，并在报告追加"设计漂移修订"摘要
- **汇总报告按功能章节化更新**，不整份重写
- **Preamble 每步执行前必须运行**：注入进度状态、历史 decisions、前序产出摘要（只取片段不读全文）、相关 Memory（若环境支持，最多 3 条）——细节见 `references/commands.md`
- 每步完成暂停等待确认（requirement→design 连续执行、verify 零问题自动通过除外），交互格式统一 `y — 继续 / s — 跳过`；用户随时可说"跳过"或"回退到{步骤}"

## 交互速查

| 场景 | 命令 |
|------|------|
| 新功能完整流水线 | `/fe-workflow [需求描述]` |
| 白天只出需求+设计 | `/fe-workflow --until=design <需求描述>` |
| 同流水线追加功能 | `/fe-workflow <新需求描述>`（编号自动 +1） |
| 晚上批量跑实现+验证 | `/fe-workflow --start` |
| 查看功能看板 / 断点恢复 | `/fe-workflow`（自动检测） |
| 定位某功能重跑 | `/fe-workflow --feat=2 --from=verify` |
| 小改动精简流程 | `/fe-workflow --mode=lite <描述>` |
| 单功能全自动 | `/fe-workflow --auto <描述>` |
| 接口同步 | `/fe-workflow api-sync` |
| 发布后收尾 | `/fe-workflow release` |
| CR 汇总 + PR | `/fe-workflow pr` |
| 需求/设计变更后回退重做 | `/fe-workflow rework [--feat=N] [--to=design\|implement]` |
| 输出交付清单（路由+接口+埋点） | `/fe-workflow summary` |
| MVP 完成后追加迭代需求 | `/fe-workflow followup <新需求描述>` |
| 独立验证当前分支改动 | `/fe-workflow verify` |
| 独立 E2E（存量页面/云效用例） | `/fe-workflow e2e [doc-path] [--yunxiao <ID>]` |

## references 索引（按需读取，别一次性全载）

| 当你要做 | 先读 |
|---------|------|
| 写/更新 progress.yaml、spec 模板、报告模板、状态枚举 | `references/templates.md` |
| 入口分流（新建/追加/断点恢复/看板）、Preamble、decisions、Memory、--auto/--start 详细规则 | `references/commands.md` |
| Step 1 需求分析 | `references/stages/stage-1-requirement.md` |
| Step 2 技术设计（含自审 + 冲突预检 + 合并审核） | `references/stages/stage-2-design.md` |
| Step 3 编码实现（规范前置 + 互斥检查 + files_changed 回写） | `references/stages/stage-3-implement.md` |
| Step 4 代码验证（Lint/Test/QA+CR + 问题确认交互） | `references/stages/stage-4-verify.md` |
| Step 5 E2E 测试（A/B/C 三种驱动模式） | `references/stages/stage-5-e2e.md` |
| 新项目 E2E 环境一次性接入（安装 + config 模板） | `references/e2e-setup.md` |
| `/fe-workflow api-sync` | `references/commands/api-sync.md` |
| `/fe-workflow release` | `references/commands/release.md` |
| `/fe-workflow pr` | `references/commands/pr.md` |
| `/fe-workflow rework` | `references/commands/rework.md` |
| `/fe-workflow summary` | `references/commands/summary.md` |
| `/fe-workflow followup` | `references/commands/followup.md` |
