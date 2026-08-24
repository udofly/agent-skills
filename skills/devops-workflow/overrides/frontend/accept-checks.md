# frontend override — 阶段5 收尾验收检查项（前端）

> profile=frontend 时：**完全沿用 `references/stages/stage-5-accept.md` 的验收门机制**——独立 verifier（按 capability agent-tier 降级）只读产报告、PENDING_ACCEPT_REVIEW 三态裁决人工门、auto_accept_pass / auto_accept_fix 协议、approve 后修复重跑、防卡死四步——**只替换 verifier 的"检查项清单"为下方前端版**（删除 DB 迁移，加入前端契约一致性与可选 E2E）。

## verifier 检查项（替换后端的"全量单测/语法编译/跨模块契约/DB迁移"）

verifier（只读，不改任何代码）对本需求做全局回归与一致性把关：

1. **任务清单闭合**：progress.md 任务全部 DONE、各任务审查结论 PASSED。
2. **静态检查（Lint）**：verifier（**只读**）按项目包管理器（见 router.md §8）跑 lint 对本需求 files_changed，**只报告新增 error**（原有不阻塞）。
   - **fix 6：判"新增 vs 原有"需诊断基线**——**编码前**先记 files_changed 涉及文件的 lint/typecheck **原始诊断**为质量基线；无基线时**收窄为"files_changed 文件里、改动行附近的新错误"**，不误伤项目原有错误。
   - 发现的 error 进下方问题清单，走三态裁决 / `auto_accept_fix` 后由 **executor** 修，**verifier 不 Edit 任何代码**。
3. **类型检查**：按项目实际脚本（`pnpm type-check` / `nuxi typecheck` / `vue-tsc` / `tsc`，见 router.md §8）无新增报错（同 fix 6 基线口径），只报告。
4. **单元测试**：有新增核心纯函数则按项目脚本跑单测（vitest/jest）全通过；项目有既有测试则跑全量确认无回归；无核心函数则标注跳过（页面组件交互交给 E2E，不在此测）。
5. **前端契约一致性**（替换"跨模块契约闭合"）：对照 design-consensus 的前端契约节（最新契约，含 plan/CR 同步修订）校验——路由注册与设计一致、消费接口路径/入参/出参一致、Pinia store 字段一致、emitter 事件名/payload 一致；跨功能复用点（followup 继承的路由/接口/store）无破坏。
6. **迁移检查**：**N/A（前端无 DB 迁移）**——本项直接标 N/A，不检查。

结果写入 `.task/[milestones/{里程碑}/]acceptance/acceptance.md`，格式（沿用 stage-5 的 PASSED/FAILED + 问题清单三态结构）：

```markdown
## 验收结果: {PASSED | FAILED}

## 检查项
- [x/✗] 任务清单全部 DONE
- [x/✗] Lint 新增代码 0 error（附摘要）
- [x/✗] 类型检查（项目脚本 `vue-tsc`/`tsc`/`nuxi typecheck`）无新增报错
- [x/✗] 单测通过或合理跳过
- [x/✗] 前端契约一致（路由/接口/store/emitter 与设计一致）
- [N/A] DB 迁移（前端无迁移）

> **E2E 不列入阶段5检查项（P1-6）**：E2E 是阶段5**通过后**才能跑的独立命令，首次验收必然 N/A，故不放进清单。阶段5 PASSED 后**提示可跑 `/devops-workflow e2e`**（见下方衔接）。

## 问题清单（PASSED 时留空；格式同 stage-5：严重度/关联任务/文件:行/问题/建议修复）
```

## 安全自动修复白名单（用于**编码 DoD / 裁决后 executor**，**不在验收环节执行**）

> ⚠️ stage-5 verifier 只读只报告，**不碰本白名单**。此白名单供**编码阶段（stage-4 DoD）主流程/executor**或**验收裁决后的独立修复 executor**使用：`--fix` 之外仅以下可 Edit，其余只报告。

| 可自动修（Edit 直接改） | 禁止自动修（只报告） |
|---|---|
| 未使用 import / 无副作用的未使用变量 | 条件判断修改（`==`→`===`） |
| 重复 import 合并 | 变量重命名、类型标注修改 |
| 多余空行/空格 | 函数参数增删 |
| 新增代码里遗留的 console.log | 任何涉及条件分支/数据流的改动 |

> 铁律：任何不确定是否影响逻辑的，一律不自动修，只标注。

## 与骨架的衔接

- **通过（PASSED）** → 按 `automation.md` 的 `auto_accept_pass` / `auto_summary` 协议处理（summary 走 `overrides/frontend/summary.md`）；若 capability 探测到 E2E 就绪，提示可跑**独立命令** `/devops-workflow e2e`（见 e2e.md，**不改五阶段状态**）。
- **不通过（FAILED）** → 完全走 stage-5 的 `auto_accept_fix` / PENDING_ACCEPT_REVIEW 三态裁决门（不变）。
- **发现设计层缺陷** → 提示 `/devops-workflow rework`（devops 的根因分层+级联，不变）。
