# templates — progress.yaml / spec / 报告模板

## progress.yaml（状态权威源）

```yaml
pipeline: {pipeline-name}
branch: feature/xxx          # 创建时的分支名，入口扫描与看板按此归属
created: YYYY-MM-DD HH:mm
updated: YYYY-MM-DD HH:mm
features:
  - id: 1
    name: coupon-list
    spec: spec-1-coupon-list.md
    mode: full               # full|lite，按功能独立
    design_approved: false   # 设计经人工审核通过后置 true（--start 只执行 true 的功能）
    steps:
      requirement: { status: pending }
      design: { status: pending, depends: [requirement] }
      implement: { status: pending, depends: [design] }
      verify: { status: pending, depends: [implement] }
      e2e: { status: pending, depends: [implement] }
    tasks:                   # full 由 design 产出、lite 由 requirement 产出精简清单；implement 逐任务更新；空数组表示尚未产出任务清单
      - id: "1.1"
        name: "utils · 登录校验纯函数 + 单测"
        complexity: simple   # simple|normal|complex（对应简单/普通/复杂）
        scope: "src/utils/loginUtils.ts, test/loginUtils.test.ts"
        status: pending      # pending|in-progress|done|blocked
        skip_cr: true        # complexity=simple 时 true，normal/complex 时 false
      - id: "1.2"
        name: "demo · 登录页面组件 + 路由注册 + inline mock"
        complexity: normal
        scope: "src/views/demo/Login.vue, src/router/routerKey.ts, src/router/index.ts"
        status: pending
        skip_cr: false
    files_changed: []        # implement 完成后回写实际改动文件列表
  - id: 2
    name: coupon-export
    spec: spec-2-coupon-export.md
decisions: []                # 每条记录必须带 feature 字段
shipped: []                  # release 子命令按功能追加
```

- **status 枚举**：`pending` | `in-progress` | `done` | `skipped` | `blocked`
- **decisions 格式**：

```yaml
decisions:
  - feature: coupon-export
    step: design
    time: "YYYY-MM-DD HH:mm"
    content: "与 #1 重叠改动 CouponList.vue，约定 #1 先实现，#2 基于其改动编写"
```

- **shipped 格式**（release 子命令写入，按功能一条）：

```yaml
shipped:
  - feature: coupon-list
    date: "YYYY-MM-DD HH:mm"
    pr_url: "{PR URL}"
    branch: "{分支名}"
```

## spec 文档模板

文件名 `spec-{n}-{feat-name}.md`。requirement 写「基本信息 + 一、需求」，design 追加「二、设计 + 自审修订」。

### 模板 A：新功能（需要新页面/新路由）

```markdown
# {功能名称} 需求与设计文档

## 基本信息
- **功能名称**: {中文名}
- **功能标识**: {feat-name}
- **需求类型**: 新功能
- **创建日期**: {YYYY-MM-DD}
- **优先级**: P0/P1/P2
- **状态**: 待设计

## 一、需求

### 需求背景
{为什么要做这个功能，解决什么问题}

### 功能描述
#### 核心功能
- {功能点1}

#### 用户操作流程
1. {步骤1}

### 数据需求
#### 列表字段
| 字段名 | 类型 | 说明 |
|--------|------|------|

#### 搜索/筛选条件
| 条件 | 类型 | 说明 |
|------|------|------|

#### 表单字段（新增/编辑）
| 字段名 | 类型 | 必填 | 校验规则 | 说明 |
|--------|------|------|----------|------|

### 接口需求
{一句话概括：已有 Apifox 接口 / 待定 - 使用 mock 数据。详细接口在「二、设计」的"接口与 Mock"章节展开，此处不重复}

### 非功能需求
- 性能要求 / 兼容性: {如有}

### 参考资料
- {截图/文档/原型链接}
```

> **去重说明**：需求部分不单列"页面清单"——页面及其路由、文件在「二、设计」的"改动文件清单"中一并呈现，避免两处重复维护。

### 模板 B：功能扩展 / Bug修复 / 重构优化

```markdown
# {功能名称} 需求与设计文档

## 基本信息
{同模板 A，需求类型改为：功能扩展 / Bug修复 / 重构优化}

## 一、需求

### 需求背景
{为什么要做这个改动，解决什么问题}

### 功能描述
#### 改动内容
- {改动点1}

#### 用户操作流程（改动后）
1. {步骤1}

### 影响面分析
#### 改动文件清单
| 文件 | 改动类型 | 改动说明 | 原因 |
|------|---------|---------|------|

#### 改动范围评估
- **改动量**: 极小/小/中/大
- **风险等级**: 低/中/高
- **核心改动**: {最关键的 N 个文件}
- **联动改动**: {因核心改动需要同步修改的文件}

### 接口需求
{"无接口变更"，或一句话概括}

### 非功能需求 / 参考资料
{如有；代码位置引用格式 file_path:line_number}
```

> **lite 模式补充**：lite 跳过 design（无「二、设计」章节），requirement 澄清点收集产生的非阻塞未决项直接以「未决项登记」表（格式见下方设计章节模板）追加在「一、需求」末尾，作为该功能唯一登记处。

### 设计章节模板（design 追加到 spec 末尾）

```markdown
## 二、设计
- **项目类型**: {H5 移动端 / Nuxt SSR / 后台管理 / 小程序}
- **设计日期**: {YYYY-MM-DD}

### 改动文件清单
| 页面/模块 | 路由 | 文件 | 改动类型 | 说明 |
|----------|------|------|---------|------|

### 路由设计
{按项目编码规范 skill 声明的路由模式}

### 页面组件设计
#### {PageName}.vue
- **组件结构**: {按项目 UI 框架描述}
- **核心逻辑**: {状态管理、事件处理、生命周期}

### Service/Request 层设计
{按项目编码规范 skill 声明的请求层模式}

### 接口与 Mock
#### 已有接口（来自 Apifox）
#### Mock 数据设计（待接口）

### 权限设计（后台项目适用）
| 权限常量名 | 值 | 用途 |
|-----------|-----|------|

### 状态管理
{如需 store 则设计结构；简单页面不需要}

### 组件交互流程
{只写需求部分"用户操作流程"未覆盖的实现细节，不复述业务流程}

### 未决项登记
{所有"待确认/TODO"集中成表，每条必须有处置方式；无未决项写"无"}
| 编号 | 描述 | 影响 | 处置 |
|------|------|------|------|
| U1 | {待确认内容} | {影响的功能点/文件} | {待定 / mock 占位（标 TODO(api-sync)）/ 上线前确认} |

### 注意事项
- {特殊逻辑 / 边界情况}

## 自审修订
| 项目 | 原设计 | 修订后 | 原因 |
|------|--------|--------|------|
```

## dev-tasks-{n}-{feat-name}.md（任务清单，每功能一份）

文件存放在 pipeline 目录下，与 progress.yaml 同级；**每个功能一份**，编号与 spec 一致（`spec-2-coupon-export.md` 对应 `dev-tasks-2-coupon-export.md`）——一条流水线多个功能时各自独立，互不覆盖。full 模式由 design 步骤产出；lite 模式（design 跳过）由 requirement 步骤产出精简清单（通常 1 个任务，复杂度按判定标尺评级）。

```markdown
# {feat-name} 任务清单

> 由 design 步骤产出，implement 按任务逐一推进。
> 复杂度：简单（文案/样式/常量/单文件小逻辑）→ 普通（单页面业务/新组件/既有页面加功能块）→ 复杂（新页面完整链路/支付资金/跨多 views 模块）

## 任务总览

| 任务 ID | 名称 | 复杂度 | 状态 |
|---------|------|--------|------|
| 1.1 | utils · 登录校验纯函数 + 单测 | 简单 | PENDING |
| 1.2 | demo · 登录页面组件 + 路由注册 + inline mock | 普通 | PENDING |

## 编码调度

{串行（1.2 依赖 1.1 的 utils 导出，无可并行任务）}
或
{并行（1.1 和 1.2 改动文件无重叠，可并行实现，顺序提交）}

## 任务详情

### 1.1 {任务名称}（简单）

**工作范围**
- `src/utils/loginUtils.ts`
- `test/loginUtils.test.ts`

**DoD 检查项**
- [ ] ESLint 0 error（改动文件，`--max-warnings 0`）
- [ ] 单测全量通过（`npx vitest run`）
- [ ] 功能主链路手动验证

**状态**: PENDING

---

### 1.2 {任务名称}（普通）

**工作范围**
- `src/views/demo/Login.vue`（新增）
- `src/router/routerKey.ts`（追加路由名）
- `src/router/index.ts`（追加路由配置）

**DoD 检查项**
- [ ] ESLint 0 error（改动文件，`--max-warnings 0`）
- [ ] vue-tsc 无新增报错
- [ ] 功能主链路手动验证

**CR 门控**: 完成 DoD 后派独立子代理扫描，C 类问题人工三态裁决（ACCEPTED/REJECTED/MODIFIED）后由独立修复子代理修复。

**状态**: PENDING
```

**复杂任务附加要求**：complexity=complex 的任务，详情中须含「**实现方案（mini-LLD）**」小节，四项必含——①改动文件清单（路径+操作+一句话说明）②改动步骤序列（含依赖顺序）③关键签名（函数签名 / 组件 props·emits / store 字段）④测试点清单。由 implement 的 4.1 产出并经用户确认后才编码（见 stage-3-implement.md）。

**更新规则**：
- 产出时写入完整清单（progress.yaml tasks 数组 + 本功能 dev-tasks 文件同步）：full 模式在 design 步骤，lite 模式在 requirement 步骤
- implement 每完成一个任务：dev-tasks 文件对应任务的「状态」改为 DONE/BLOCKED，progress.yaml tasks[].status 同步更新
- 不合并整份重写，只 Edit 对应任务的状态行

## verify-report.md（汇总报告，按功能分章节）

每条流水线一份，每个功能一个 `## #{id} {feat-name}` 章节，更新时只覆盖本功能章节：

```markdown
# {pipeline-name} 代码验证报告

## #{id} {feat-name}
- 验证日期: {YYYY-MM-DD}　项目类型: {类型}　分析范围: 本功能 files_changed（{N} 个文件）

### 一、静态检查（Lint）
- 新增代码错误：{N} 个（--fix 修复 {M} 个）；原有代码错误：{K} 个（不在本次改动范围）

#### 安全自动修复（已执行）
| 文件 | 问题 | 修复方式 |
|------|------|---------|

#### 需手动处理（涉及逻辑）
| 文件 | 问题 | 建议 |
|------|------|------|

### 二、单元测试（Test）
- 状态：{执行 / 跳过（无新增核心函数）}
- 新增用例 {N} 个，通过 {N}；回归测试：{通过/无已有测试}

| 文件 | 用例名称 | 状态 |
|------|---------|------|

### 三、QA + CR（独立子代理审查）

#### 需求覆盖度
| 功能点 | 状态 | 备注 |
|--------|------|------|
覆盖率: {百分比}

#### 问题清单
| # | 级别 | 问题 | 文件:行号 | 处理 |
|---|------|------|----------|------|
{级别：A 清理类（主流程自动修复）/ B 建议项（不阻塞）/ C 阻塞项（人工三态裁决）。C 类「处理」列回填裁决结果：ACCEPTED / REJECTED（附理由）/ MODIFIED（附说明），已采纳项修复后标「已修复」}

#### 维度评分（各 /10）
| 逻辑完整性 | 边界处理 | 安全性 | 性能 | 用户体验 | 变更影响 | 风格一致性 | 项目规范 |
|-----------|---------|--------|------|---------|---------|-----------|---------|

### 总评
- QA 评分: {0-10}/10；Lint: {状态}；测试: {状态}；C 类阻塞项: {N} 个
- 状态: {通过 / 有 N 个问题待确认}
- 建议 commit message: `feat/fix(scope): description`
```

## e2e-report.md（汇总报告，按功能分章节）

```markdown
# {pipeline-name} E2E 测试报告

## #{id} {feat-name}
- 测试日期: {YYYY-MM-DD}　框架: Playwright　设备模拟: {如 Pixel 5}
- 驱动模式: {A 需求+设计驱动 / B 现有文档驱动 / C 测试用例驱动}
- 用例来源: {spec 文件 / 文档路径 / 云效用例库+目录}

### 用例分流
| 标签 | 数量 | 说明 |
|------|------|------|
| ✅ 可 E2E | {N} | 已生成用例 |
| 🔒 需登录 | {N} | {已生成 / skipped：缺测试 token} |
| 🧩 需 mock | {N} | JSBridge / 原生能力，未生成 |
| ⬜ 不可 E2E | {N} | 白盒断言，建议单测 |

### 测试概览
- 用例 {N} 个，通过 {N}，失败 {N}（已修复 {M}）；截图 {N} 张；耗时 {N}s

### 测试用例清单
| 用例名称 | 状态 | 耗时 | 截图 |
|---------|------|------|------|

### 失败用例分析 / 发现的功能 Bug（如有）
| 用例 | 失败原因 | 类型（测试问题/功能bug） | 处理 |
|------|---------|------------------------|------|
```

## start-report.md（批量执行总结）

```markdown
# 批量执行报告 — {YYYY-MM-DD}

## 执行概览
| # | 功能 | implement | verify | e2e | 状态 |
|---|------|-----------|--------|-----|------|
| 1 | coupon-list | ✅ | ✅ 8.6/10 | ✅ 4/4 | 完成 |
| 3 | coupon-stats | ❌ | — | — | blocked：{原因} |

## 逐功能 commit 建议（按功能分组，依次提交）
### #1 coupon-list
files: {files_changed 列表}
commit: feat(coupon): 新增优惠券列表
```

- blocked 功能列明原因和建议的人工处理方式；本报告是早上人工按功能逐个 commit 的依据。

## api-sync-report.md（接口同步报告）

```markdown
# {feat-name} 接口同步报告 — {YYYY-MM-DD}

## 映射结果
| Mock 位置 | Apifox 接口 | 状态 |
|-----------|------------|------|
| {file:line} | {method} {path} | 已替换 / 保留（接口未就绪） |

## 变更文件
{文件列表}

## 验证
- 残留 mock 标记: {0 或清单}；类型检查: {通过/失败详情}
```
