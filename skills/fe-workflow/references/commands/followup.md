# /fe-workflow followup — 追加后续需求（继承上下文）

在已完成功能的基础上追加新需求，自动继承已有设计上下文（已知路由/接口/store 结构），避免重建流水线或从零分析。适合"先做 MVP，再迭代"的常见场景。

## 命令格式

```
/fe-workflow followup [--feat=<id|name>] <新需求描述>
```

- `--feat`：指定基于哪个已完成功能的上下文继承（不指定时自动取流水线内最后一个 done 功能）
- 新需求描述：本次追加功能的一句话描述

## 与直接追加功能的区别

| 场景 | 用哪个 |
|------|--------|
| 全新独立需求，与已有功能无关联 | `/fe-workflow <需求描述>`（普通追加） |
| 在已有功能上迭代（复用路由/组件/接口）| `/fe-workflow followup <描述>`（继承上下文） |

## 执行步骤

### 1. 定位父功能

- `--feat` 指定 → 直接定位
- 未指定 → 取 progress.yaml 中 steps.e2e 或 steps.verify 为 done 的最新功能

### 2. 加载继承上下文

从父功能 spec「二、设计」提取：
- 已有路由（routerName + path）
- 已消费的接口（MwpApi 常量 + 函数名）
- 已定义的 Pinia store state
- 已定义的 emitter 事件
- files_changed（已改动文件，新任务的改动应尽量与其对齐而非重建）

### 3. 新增功能条目

在 progress.yaml features 数组追加新功能（id 取最大值 +1），并在 Preamble 输出中标注"继承自 #{父功能id}"。

### 4. 执行 requirement 步骤

按 stage-1-requirement.md 正常执行，但在需求分析时：
- 自动注入父功能的设计上下文（路由/接口/store）
- 影响面分析重点关注**与父功能的交叉点**（共用组件、共用接口、同一 store 字段）
- 若新需求只是扩展已有页面，建议 lite 模式

### 5. 后续正常推进

从 design 步骤继续，设计时优先复用父功能已有的接口/组件，不重复定义。

## 继承上下文在 Preamble 中的呈现

```
=== Preamble: design ===
流水线：3.42-tieba（分支 feature/3.42-tieba）
当前功能：#2 tieba-reply（followup，继承自 #1 tieba-post）
继承上下文：
  - 路由：im.tieba-post（/im/tieba/:tid）已存在，本功能复用
  - 接口：mwp.kjs_im.tieba.post 已在 MwpIm.ts，本功能可直接调用
  - store：useStoreTieba 已有 postList 字段
===
```

## Guardrails

- followup 不复制父功能的 spec，只注入上下文摘要；新功能独立建 spec 文件
- 继承的接口/路由**不重复定义**，直接引用并在设计中标注"复用 #{父功能id}"
- followup 产出的新功能与父功能是**同级关系**（不是子任务），各自独立 files_changed 和 verify
