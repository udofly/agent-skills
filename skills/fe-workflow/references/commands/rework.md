# /fe-workflow rework — 流水线回退

将目标功能的指定阶段（及其之后的所有阶段）重置为 `pending`，用于需求/设计变更或发现缺陷时回退重做。

## 命令格式

```
/fe-workflow rework [--feat=<id|name>] [--to=<step>]
```

- `--feat=<id|name>`：目标功能（不指定时展示看板让用户选择）
- `--to=<step>`：回退到哪个步骤（`requirement` | `design` | `implement` | `verify` | `e2e`），该步及其之后全部置 `pending`

## 执行步骤

### 1. 读取进度 + 定位功能

读取 progress.yaml：
- `--feat` 指定 → 直接定位该功能
- 未指定 → 展示看板（格式同断点恢复看板），让用户选择目标功能

### 2. 确定回退范围

按步骤顺序（`requirement → design → implement → verify → e2e`），从 `--to` 指定步骤开始，该步及其之后所有步骤状态一律置 `pending`。

附加重置规则：
- `--to=requirement` 或 `--to=design`：同步将 `design_approved` 重置为 `false`
- `--to=implement` 或更早：同步将 `tasks` 数组中所有任务的 `status` 重置为 `pending`（任务清单本身保留，仅重置状态）
- `files_changed` 保留（记录上一轮实现范围，供参考），不清空

若目标步骤已是 `pending` → 提示"该步骤已是 pending，无需回退"并退出。

### 3. 确认输出

输出回退范围，等待用户确认（`y/n`）：

```
回退范围 — 功能 #{id} {name}：
  design:     done → pending  （design_approved 置 false）
  implement:  done → pending  （tasks 全部重置 pending）
  verify:     done → pending
  e2e:        skipped → pending
确认执行？(y/n)
```

用户 `n` 或取消 → 退出，不写任何文件。

### 4. 写入 progress.yaml

用户确认后：
1. 批量更新目标步骤及之后的 `status` 为 `pending`
2. 按需重置 `design_approved` / tasks
3. 追加 decisions 记录：

```yaml
decisions:
  - feature: {name}
    step: rework
    time: "YYYY-MM-DD HH:mm"
    content: "回退到 {step}，原因：{用户说明 或 '未说明'}"
```

4. 更新 progress.yaml 顶层 `updated` 时间戳

### 5. 输出完成提示

```
✅ 已回退 #{id} {name} → {step}
下一步：执行 /fe-workflow --feat={id} 从 {step} 继续
```

## Guardrails

- **不做跨功能级联分析**：前端 SPA 无跨模块契约依赖，rework 仅操作目标功能自身的进度状态
- **不删除产出文件**：spec、verify-report、e2e-report 等文档保留原内容（回退后重新执行会覆盖相应章节）
- **不执行任何 git 操作**：已提交的代码改动需用户自行处理（通常 git revert 或手动清理）
- **rework 本身不是流水线步骤**，不写入步骤 status，只写 decisions 记录
