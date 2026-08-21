# Step 3 — 编码实现（implement）

根据 spec 的设计章节（lite 模式为需求部分），按项目规范生成完整功能代码。

## 前置检查

1. **文档就绪**：full 模式要求 spec 含「二、设计」章节 + design 产出的 `dev-tasks-{n}-{feat-name}.md` 存在；lite 模式要求「一、需求」+ requirement 产出的精简任务清单存在（缺失则按 stage-1 步骤 7 的 lite 规则先补产，再继续）
2. **【多功能互斥】** 同流水线内不得有其他功能的 implement/verify/e2e 处于 `in-progress`——写代码阶段同一时刻只允许一个功能进行；冲突时提示先完成或标记 blocked
3. **【commit 边界提示】** 工作区存在其他功能的未提交改动（对照其 files_changed）→ 提示"建议先按功能 commit 上一个功能的改动再继续"，**提示但不阻断**
4. **分支安全**：在 master/main/develop 上 → AskUserQuestion 警告并建议创建 `feature/{name}` 分支后再继续

## 执行步骤

### 1. 【强制·阻断性前置条件】加载项目编码规范 skill

> **⛔ 阻断规则：必须通过 Skill tool 实际调用项目编码规范 skill，在调用返回结果之前，禁止编写任何业务代码（包括 Service、页面、路由、权限）。"已知规范内容"或"上下文中已有规范"不能替代实际调用——每次编码都必须产生一次 Skill tool call。违反此规则等同于步骤未执行，代码需要重写。**

解析顺序（找到即执行）：
1. `docs/pipeline/config.yaml` 的 `coding_standard_skill`
2. 项目 `.claude/CLAUDE.md` 声明的编码规范技能名
3. 按项目特征自动匹配 SKILL.md「项目约定」的映射表——以**语义名**（kejinshou-h5-vue / kejinshou-h5-nuxt / backend-page / mp-taobao）在当前可用 skill 列表中定位，前缀 `fe-*`/`lc-*`/无前缀均可命中，唯一命中即调用；零或多个命中 → 走第 4 条
4. 都没有 → 提示用户在 CLAUDE.md 或 config.yaml 登记，不得凭猜测编码

> 规范 skill 中定义的组件库、请求模式、路由模式、样式规范、命名约定，优先级高于本文件的通用规范。

### 2. 获取接口数据

- Apifox MCP 可用 → 按接口文档定义 Service/Request 层
- 不可用或接口未就绪 → 生成 mock 数据，代码中标注 `// TODO: 替换为真实接口`（api-sync 子命令按此标记扫描）

### 3. 读取相似模块作为参考

找到与当前功能最相似的已有模块，读取其关键文件作为编码风格参考。

### 4. 按任务逐一实现（任务清单驱动）

读取本功能的 `dev-tasks-{n}-{feat-name}.md` 与 progress.yaml tasks 数组，筛选 `status: pending` 的任务（按 id 升序），**逐任务**依次执行下述流程（同一时刻只推进一个任务，完成后再开启下一个）：

---

#### 4.0 任务启动

- 输出："▶ 开始任务 {id} [{复杂度}] {name}"
- 更新本功能 dev-tasks 文件该任务状态行为 `IN-PROGRESS`
- 更新 progress.yaml tasks[].status 为 `in-progress`

#### 4.1 任务级设计确认（仅 complex 任务，mini-LLD）

复杂任务动手编码前，先产出**结构化迷你 LLD**，写入本功能 dev-tasks 文件该任务详情下的「实现方案（mini-LLD）」小节，四项必含：

1. **改动文件清单**：路径 + 操作（新建/修改）+ 一句话说明
2. **改动步骤序列**：按执行顺序，标注步骤间依赖（先改 A 才能改 B）
3. **关键签名**：新增/修改的函数签名、组件 props/emits、store 字段
4. **测试点清单**：用例名 + 覆盖点

> 为什么多这一步：complex 的定义就是支付/资金/新页面完整链路/跨多模块——方向错了事后 CR 救不回来，把设计评审挡在写码之前比返工便宜。四项之外不展开，保持轻量。

然后向用户输出 mini-LLD 摘要（文件清单 + 关键步骤 + 签名要点），等待确认：
- **只有显式回复 `y` 或 `approve` 才算确认**；用户的其他消息（讨论、补充要求、"没问题"）一律视为反馈——据此调整 mini-LLD 后重新展示，绝不推断确认意图
- `--auto` 模式 → 自动自检四项齐全性，缺项补齐后通过，不暂停

**mini-LLD 确认后的设计漂移同步**：若 mini-LLD 相比 spec「二、设计」调整了以下任一项，必须立即回写对应章节（不等到 verify）：

| 变化类型 | 回写位置 |
|---------|---------|
| 路由 params/query 字段增删 | 「路由设计」章节 |
| 接口路径/入参/出参结构变化 | 「接口与 Mock」章节 |
| Pinia store state 字段变化 | 「状态管理」章节 |
| emitter 事件名或 payload 变化 | 「组件交互流程」章节 |

回写后在 decisions 追加一条记录（step: implement，content: "方案调整：{变化描述}"）。

#### 4.2 生成代码

严格遵循已加载的项目编码规范 skill（组件库、请求层、路由、权限、Toast、常量管理等均以其为准）。按任务工作范围生成，通用顺序：

1. 配置常量（如需新增枚举/常量）
2. Request/Service 层（如需新增接口）
3. 路由配置（如需新增路由）
4. 页面/组件代码

#### 4.3 DoD 自检

- TypeScript 类型完整；导入路径正确（跨模块用 `@/`）
- 遵循项目现有代码模式（对比参考模块）
- mock 数据结构与接口定义匹配，已标注 `// TODO(api-sync): 待真实接口替换`
- `npx eslint {本任务改动文件} --max-warnings 0`（自动 `--fix` 后重新检查）
- 有新增核心纯函数时：`npx vitest run {对应测试文件}`（0 failed）

若 DoD 未通过 → 修复后重跑，**不推进到 CR 门控**。

#### 4.4 CR 门控（仅 normal / complex 任务，simple 任务跳过）

**必须派独立子代理**（全新上下文，只读权限）扫描本任务 diff + spec：
- 提供：spec 相关章节、本任务 files_changed、`git diff -- {本任务改动文件}` 的 diff
- 子代理输出问题清单（A/B/C 三级，规则同 stage-4-verify.md 阶段三），**只产清单不改码**
- **C 类问题** → 暂停，主流程逐条展示，用户对每条裁决：**ACCEPTED**（要修）/ **REJECTED**（不修，附理由）/ **MODIFIED**（改法调整，附说明）；口头裁决由主流程回填任务说明，**全部裁决完成且用户显式 `approve` 后**才进入修复——裁决信息只是提供信息，不等于修复授权，绝不推断
- **修复已采纳项**：派**独立修复子代理**（全新上下文）——输入裁决清单 + spec 相关章节 + 本任务 diff，只改 ACCEPTED/MODIFIED 项（REJECTED 一律不动，MODIFIED 按用户说明改）；返回后主流程复验（重跑本任务 DoD 检查）。为什么派新子代理：主流程就是刚写出这段代码的上下文，带着"当初为什么这么写"的认知去修，容易修表面不修根因
- **零 C 类** → 自动通过（B 类写入任务说明，A 类主流程自动修复）；全部 REJECTED 同零 C 类处理，跳过修复直接复验

#### 4.5 任务完成

- 更新本功能 dev-tasks 文件该任务状态行为 `DONE`（有 CR 说明的追加"CR 通过"或"跳过 CR（简单任务）"）
- 更新 progress.yaml tasks[].status 为 `done`
- 输出："✅ 任务 {id} 完成"
- 继续下一个 pending 任务；全部完成则进入步骤 5

---

### 5. 【必做】回写 files_changed

所有任务完成后，将本功能实际新增/修改的文件列表（汇总各任务工作范围去重）写入 progress.yaml 该功能的 `files_changed`——这是功能间代码边界，verify/e2e 分析范围与 commit 分组都依赖它。

### 6. 暂停

`是否继续 Step 4（代码验证）？ y — 继续 / s — 跳过`

## Guardrails

- **【强制·阻断】编码规范 skill 必须实际 Skill tool 调用**，`--auto`/`--start` 同样不可跳过，未调用不得编码
- **complex 任务未经 mini-LLD 确认不得编码**：四项（文件清单/步骤序列/关键签名/测试点）缺一即不完整，落盘到 dev-tasks 文件后才展示确认
- **任务级 CR 分流规则（硬性）**：simple 任务 DoD 通过后直接标 DONE，**禁止**对 simple 任务派 CR 子代理；normal/complex 任务 DoD 后**必须**派独立子代理 CR（全新上下文，只读权限，只产 A/B/C 清单），C 类经三态裁决 + `approve` 后由独立修复子代理修复；`--auto` 模式同样执行 CR，C 类问题自动决策（按 config.yaml `auto_fix_rounds`）
- **任务状态双写**：每个任务完成后本功能 dev-tasks 文件状态行 + progress.yaml tasks[].status 必须同步更新，不得只写一处
- 必须遵循项目现有代码风格，不引入新模式；不同项目的组件体系不得混用
- mock 数据必须标注 TODO 注释，便于 api-sync 替换
- 不创建不必要的 store，简单状态用组件内 ref
- 不过度封装，保持与项目其他模块一致的复杂度
- 功能扩展型需求可直接基于需求部分编码，不强制要求设计章节
