# frontend overlay — 昼夜工作流

> profile=frontend 的两个开关：**白天 `--until=design`** + **夜间 `--start` 批量（v1 实现：只跑不 commit + 重叠预警/复验）**。**纯加法**：复用 devops 的“需求/里程碑”模型与人工门，不弱化门禁、不引入 fe 的 pipeline 目录、状态写 Markdown `progress.md`、**全程零 git 写操作**。后端 profile 不启用。

## 1. `--until=design`（白天：只出设计）

**`--until` 必须持久化（P4），当前仅开放 `design`（P1-7）。**

- `/devops-workflow start {需求名} --until=design`（或对已存在需求 `next --until=design`）：router 把 `run-until: design` 写进该需求 progress.md `## overlay` 区（持久化）。
- 走到**阶段3 设计审核门**；`/devops-workflow approve` 通过后，router 检测 `run-until: design`，**阻止 `auto_advance` 进阶段4**，流水线结束并清掉 `run-until`。
- **P1-7 校验**：`--until=<非 design>` → 报错停止、不写字段；需求**已进阶段4/5** 再传 `--until=design` → 拒绝（避免留无效字段）。

> 门禁不变：设计审核仍是公司清单式人工门、只认 `/devops-workflow approve`（清单走 design-contract.md §2）。设计 approve 时公司 stage-3 已在 design-consensus 追加 `## 设计确认: APPROVED`——`--start` 复用该标记。

## 2. `/devops-workflow --start`（夜间批量）— v1 实现：**只跑不 commit + 重叠预警/复验**

模型（= fe-workflow 的批调度思路）：**串行跑各单元的 implement→verify，不执行 git 写操作、不 commit；早上人工看 start-report 自己提交。** `--start` 负责“跑 + 报告 + 污染控制”，**不承诺自动拆干净 commit**——重叠文件的提交拆分交给人，但验证有效性由 §2.5 的后置复验兜住。

### 2.1 选取（扫描单位 = `需求ID[#里程碑]`）
满足**全部**条件才入批：
- `progress.md` 固化 **`profile: frontend`**（backend 单元绝不入批，护"backend 不变"）；
- design-consensus 已含 **`## 设计确认: APPROVED`**（复用 stage-3 既有标记）；
- 阶段4 未开始（DEVELOPING 之前或任务全 TODO）；
- 非公司既有 BLOCKED，且 overlay 无 `batch-result: failed|contaminated`。
为空 → 提示"没有已审核待实现的前端需求"结束。开跑前**输出执行清单**。

### 2.2 顺序（遵守公司里程碑依赖）
多里程碑**按公司里程碑依赖关系排序**（前置未就绪的不先跑），不是只按创建时间；decisions 有跨需求顺序约定的按约定，其余按需求 ID。

### 2.3 批前重叠预检（P0-4/5：提交只警告，执行受污染规则约束）
- 按各单元 design/plan 的**预期改动文件清单**两两比对，找被多个单元触碰的文件；
- 写进 start-report「重叠文件」区：`文件 → 涉及需求 + 建议`（有依赖序→合并 commit 或按序挑 hunk；无依赖→早上人工挑 hunk）；
- 重叠本身不自动拆 commit；执行可继续，但必须记录“前序已完成单元待后置复验”。若重叠单元失败，按 §2.5 跳过后续重叠单元。

### 2.4 串行执行（零 git）
- 一个单元完整跑完 **implement→verify** 再下一个，禁止交叉（否则 verify 范围混）；
- 每个单元**跑前重探 capability**（P0-7，跨会话 agent-tier 可能变）；
- 每个任务用「executor 前基线 → 任务专属 patch」记自己的 `files_changed`（P0-4），让 CR 只归因本任务改动；阶段5仍按公司协议做全局回归，失败残留造成的运行污染由 §2.5 控制；
- **批内自动推进**：`--start` 外层调度器在任务 DONE、任务切换、阶段4→5等普通边界主动继续，不因 `auto_advance=false` 停下来等 `next`；这只替代“下一步命令”，不替代任何人工裁决。
- **门控读取公司 `.workflow-config`**：`auto_plan_check` / `auto_cr_minor` / `auto_accept_fix` 能自动处理的照协议处理；未开启或遇到 MAJOR/design-level/超限时保留公司 `PENDING_PLAN_REVIEW` / `PENDING_CR_REVIEW` / `PENDING_ACCEPT_REVIEW`。编码前的 `PENDING_PLAN_REVIEW` 写入待办后可继续其他独立单元；编码后的 CR/验收门按 §2.5 停止整批。**绝不使用不存在的 devops `--auto` 语义、绝不擅自 approve。**
- **编码规范 skill 阻断式前置每单元编码前仍必须实际调用**；
- **E2E 不在批量内**（独立命令，早上人工按需补跑）。

### 2.5 失败、门控污染与重叠后置复验

任务专属 patch 只能隔离“谁改了什么”，**不能隔离失败代码对后续 lint/typecheck/test 的运行时影响**，因此按以下规则处理：

> 本节“工作区改动”专指**产品源码、测试、配置等实现文件**；本次调度必然产生的 `progress.md`、`.task/` 报告和 `.start-report.md` 等流程产物不计入污染判断，但仍必须保留在变更清单中。

1. **失败且无产品工作区改动**：overlay 写 `batch-result: failed` + 原因进 decisions，安全继续下一个。
2. **失败且留下产品工作区改动**：记录失败单元的实际文件；先跑可用的最小 lint/typecheck 健康检查。
   - 出现相对批前基线的新增诊断 → 写 `batch-result: contaminated`，**停止整批**，避免后续需求被错误归因。
   - 无可用健康检查命令、无法证明工作区仍健康 → 同样按 `contaminated` 停止整批，不猜测可继续。
   - 健康检查通过 → 可继续无依赖且文件不重叠的单元；依赖失败单元或与其文件重叠的后续单元一律跳过，报告记 `blocked-by-predecessor`，不改公司主状态。
3. **成功单元之间存在重叠**：后一个单元完成后，对所有被它覆盖过文件的前序 COMPLETED 单元重新执行公司阶段5验收；若验收失败，按公司协议进入 `PENDING_ACCEPT_REVIEW`，并追加 `batch-result: revalidation-required`；无法立即复验时也写该 overlay 标记。start-report 不得继续宣称该前序单元稳定完成。
4. **标准人工门按是否改码分流**：
   - `PENDING_PLAN_REVIEW` 出现在编码前，仅有 plan/progress 等流程产物：记入报告待办，可继续执行**无依赖且文件不重叠**的其他单元。
   - `PENDING_CR_REVIEW`、`PENDING_ACCEPT_REVIEW`，或 T3 的 `awaiting-review: CR|acceptance` 出现在编码后：源码尚未完成裁决/验收，**立即停止整批**并写入报告待办；不得用后续单元的阶段5全局回归替代当前门，也不得把未确认代码视为安全基线。

> 批量自身的失败使用 overlay `batch-result`，不向公司未完整枚举的主状态集合新增状态；如果公司原阶段已经按既有协议写 BLOCKED，则保留并在报告中如实展示。

### 2.6 产出 start-report（固定位置，零 git）
**固定写 `{讨论根目录}.start-report.md`**：执行概览 + 每单元 `files_changed` + 建议 commit message + 重叠文件与后置复验结论 + 失败/污染 + **标准待人工门/T3 外部审查清单**。**commit 全部由早上人工按报告执行，`--start` 不执行 git 写操作。**

```markdown
## start-report — {YYYY-MM-DD}
| 需求[#里程碑] | implement | verify | 状态 |
|---|---|---|---|
| order/取消优化 | ✅ | ✅ 8.6 | 完成 |
| coupon/导出#m1 | ✅ | ✅ | 完成 |
| pay/渠道重构 | ❌ | — | failed：{原因} |
| coupon/复杂导出 | ⏸ | — | PENDING_PLAN_REVIEW：待人工确认 plan |
| im/上传 | ✅ | ⏸ | awaiting-review：CR 待外部审查；整批停止 |

## 重叠文件（人工提交时注意）
| 文件 | 涉及需求 | 建议 |
|---|---|---|
| src/router/index.ts | order, coupon | 有依赖序(order 先)，建议合并 commit 或按序挑 hunk |

## 待人工门 / 外部审查
| 单元 | 当前状态 | 下一步 |
|---|---|---|
| coupon/复杂导出 | PENDING_PLAN_REVIEW | `/devops-workflow approve coupon/复杂导出` |
| im/上传 | awaiting-review: CR | 按 expected-report 完成外部审查后再 approve |

## 污染与后置复验
- contaminated: {无 | 失败单元 + 新增诊断，若有则批量已停止}
- revalidation-required: {无 | 因重叠需重新验收的前序单元}
- batch-stopped-by-gate: {无 | 编码后人工门 + 停止位置}

## 逐需求 commit 建议
#### order/取消优化
files: {files_changed}
commit: feat(order): 订单取消优化
```

> **注**：`--start` 本质是"把单需求主链跑 N 遍 + 调度"。**先真跑通单需求主链，再依赖 `--start` 批量**——否则等于把未验证风险乘以 N。
