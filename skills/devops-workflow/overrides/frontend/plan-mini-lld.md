# frontend override — 复杂任务 plan（前端四项 mini-LLD）

> profile=frontend 时：**完全沿用 `references/stages/stage-4.1-plan.md` 的 plan 门机制**——复杂任务编码前出 plan、落盘到 `.task/plans/`、`auto_plan_check` 时 critic（或降级执行者）校验齐全性、人工 `/devops-workflow approve` 后才编码、plan 确认后同步 design-consensus 防漂移、approve 铁律——**只把 8 节后端 LLD 模板替换为前端四项 mini-LLD**。

## 前端 mini-LLD（四项必含，替换后端 8 节 LLD）

复杂任务（新页面完整链路 / 支付订单前端 / 跨 ≥2 views 模块）编码前，architect/planner（或按 capability 降级的执行者，只读、不写业务码）产出，写入 `.task/[...]/plans/{范围标签}-{X.Y}.md`：

```markdown
# {范围标签} · {任务标题} — 实现方案（mini-LLD）

## 1. 改动文件清单
| 文件路径 | 操作(新建/修改) | 一句话说明 | 对应设计契约 |
|---------|----------------|-----------|-------------|
| src/views/xxx/Detail.vue | 新建 | 详情页组件 | design §路由 im.xxx-detail |
| src/router/routerKey.ts | 修改 | 追加路由名 | design §路由 |
| src/api/MwpXxx.ts | 修改 | 新增 detail 接口 | design §消费接口 |
| src/store/useXxx.ts | 修改 | 加 detail 缓存字段 | design §store |

## 2. 改动步骤序列（按执行顺序，标依赖）
- Step 1：在 `routerKey.ts` + 路由表注册 im.xxx-detail（params: id）
- Step 2：在 `MwpXxx.ts` 加 detail 请求函数（依赖 Step 1 的路由参数约定）
- Step 3：新建 Detail.vue，调用 Step 2 的接口、渲染
- （步骤间依赖：先 A 才能 B）

## 3. 关键签名
- 函数：`fetchXxxDetail(id: string): Promise<XxxDetail>`
- 组件 props/emits：`props: { id: string }`；`emits: ['refresh']`
- store 字段：`detailMap: Record<string, XxxDetail>`

## 4. 测试点清单
- 用例名 + 覆盖点（纯函数/关键交互）：如 `formatXxx() 边界值`；`详情页加载成功渲染字段`
```

> 四项之外不展开，保持轻量（复杂任务的定义就是链路长/资金相关，把设计评审挡在写码前比返工便宜；但不把小页面过度设计）。

## 与骨架衔接（均不变）

- **`auto_plan_check`**：critic（或降级执行者）校验四项齐全性（改动文件清单 / 步骤序列 / 关键签名 / 测试点）；齐全自动 PLAN_CONFIRMED，缺项打回重出（最多 1 次）后停 PENDING_PLAN_REVIEW。
- **plan 确认后同步 design-consensus 防漂移**：若 mini-LLD 调整了路由 params/query、接口路径·入参·出参、store state、emitter 事件——必须回写 design-consensus 前端契约节（见 design-contract.md），并在 progress.md/decisions 留痕。
- **approve 铁律**：只有 `/devops-workflow approve` 才算通过；讨论/补充/"没问题"一律视为反馈，据此调整 mini-LLD 后重新等待。
