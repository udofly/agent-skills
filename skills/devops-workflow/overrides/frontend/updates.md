---
upstream_ref: upstream/main
last_sync:
  commit: 5aa80351b84fb4762815f68a4a39eb01d113cbb7
  upstream_date: 2026-08-19T19:07:28+08:00
  reviewed_at: 2026-08-24
  by: frontend-overlay-initial
---

# frontend overlay — 公司 devops 增量更新账本

> 本文件是 frontend overlay 对公司 `devops-workflow` 的**增量兼容权威账本**。默认从 frontmatter 的 `last_sync.commit` 检查到最新 `upstream/main`；日期只用于选择和展示时间窗口，commit SHA 才是防漏锚点。

## 1. 账本规则

1. 先 `git fetch upstream main` 更新远程引用，**不要先合并**。
2. 默认起点取 `last_sync.commit`；用户指定日期时，先把日期折算成上游 commit。
3. 第一轮只收集 `skills/devops-workflow/` 下的 commit 和变更文件，不通读完整目录。
4. 按 `upstream-compatibility.md` 的影响映射，只读取变化文件的 diff 和对应 frontend 文件。
5. 未映射变更必须记入报告，不能静默跳过。
6. 只有全部变化完成归因、适配和静态验证后，才把 `last_sync` 推进到目标 commit。
7. 只完成部分适配时可以追加记录，但不得推进锚点。
8. 锚点只能前进到旧锚点的后代；回溯检查只记记录，不回退锚点。

## 2. 增量检查命令

### 2.1 默认从上次兼容点检查

```bash
git fetch upstream main
git log --date=iso --format='%H %ad %s' \
  5aa80351b84fb4762815f68a4a39eb01d113cbb7..upstream/main \
  -- skills/devops-workflow/
git diff --name-status \
  5aa80351b84fb4762815f68a4a39eb01d113cbb7..upstream/main \
  -- skills/devops-workflow/
```

执行时必须从本文件动态读取 `last_sync.commit`，上方 SHA 只是当前账本值的示例，不允许在自动化里另存一份固定常量。

### 2.2 按日期检查

```bash
git rev-list -1 --before='2026-08-24 23:59:59 +0800' upstream/main
```

把结果作为起点，再执行：

```bash
git log --date=iso --format='%H %ad %s' <起点>..upstream/main -- skills/devops-workflow/
git diff --name-status <起点>..upstream/main -- skills/devops-workflow/
```

日期模式用于临时回溯或指定检查窗口。正式推进账本前，仍要确认原 `last_sync.commit..upstream/main` 没有遗漏。

### 2.3 只读取变化内容

先根据 `--name-status` 得到文件清单，再逐个读取必要 diff：

```bash
git diff --unified=40 <起点>..upstream/main -- <发生变化的公司文件>
git log --oneline <起点>..upstream/main -- <发生变化的公司文件>
```

禁止一开始全文读取所有 `references/*`。只有出现以下情况才扩大范围：

- 变化文件引用了新的公司文件或标题。
- 文件发生重命名、拆分或删除。
- diff 改变了跨阶段状态、approve 或 automation 语义。
- 变更无法映射到现有兼容表。

## 3. 每次同步的处理顺序

```text
fetch 上游
→ 读取 last_sync.commit
→ 列 commit 与 name-status
→ 按兼容映射分组
→ 只读变化 diff + 被影响 overlay
→ 形成处置计划：无需适配 / 文档适配 / router适配 / 阻断待决策
→ 合并 upstream/main
→ 处理唯一公司文件冲突（SKILL Hook）
→ 按处置计划定向修改 frontend 文件
→ 静态验证 backend 与 frontend 接线
→ 追加更新记录
→ 完整完成时推进 last_sync
```

如果一次变化超过 15 个公司文件，先按影响域分组并确定处理范围；未全部处理前不得推进锚点。

## 4. 更新记录

> 最新记录放最上方。`范围` 使用 `<旧短SHA>..<新短SHA>`；`结论` 只允许“兼容无改动 / 已适配 / 部分适配未推进 / 阻断未推进”。

| 复查日期 | 上游时间范围 | 范围 | 变化文件 | 影响的 frontend 文件 | 处置摘要 | 结论 |
|---|---|---|---|---|---|---|
| 2026-08-24 | 截至 2026-08-19 | 初始化 → `5aa8035` | 建立当前公司基线 | frontend overlay 全量静态复核 | 建立单 Hook、router、能力降级、E2E、昼夜和兼容映射基线 | 已适配 |

## 5. 待处理与未映射变化

当前无。

每次检查如果出现无法归类的上游变化，在这里追加：

```markdown
- [ ] `{上游commit}` `{文件}`：{变化摘要}
  - 未映射原因：{原因}
  - 可能影响：{范围}
  - 处理结论：{待分析 | 无影响 | 需适配}
```

只要本节存在未完成项，就不能推进 `last_sync`。

## 6. 记录模板

```markdown
| {复查日期} | {起止时间} | `{旧SHA}..{新SHA}` | {公司变化文件} | {frontend 文件} | {适配或无影响说明} | {结论} |
```

完整适配后同步更新 frontmatter：

```yaml
last_sync:
  commit: {目标完整SHA}
  upstream_date: {目标commit时间}
  reviewed_at: {实际复查日期}
  by: {执行者或流程}
```
