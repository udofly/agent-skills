---
name: lc-commit-impact-analysis
description: "Analyzes code changes for logic, bugs, and behavioral impact. ALWAYS use this skill when the user asks to analyze uncommitted changes, says things like '分析未提交' / '分析一下' / '有没有问题' / '对逻辑有啥影响' / '重新分析' / '看看这些改了什么' / '影响范围' / '未提交的内容', or is about to commit code. Also trigger on any git diff analysis request."
---

# Commit Impact Analysis Skill

## 触发场景
- 用户准备提交代码（commit、提交、准备提交）
- 用户说"分析一下"、"重新分析"、"有没有问题"、"对原来逻辑有啥影响"
- 用户询问变更范围、影响点、潜在风险
- 用户说"分析未提交"
- 用户查看未提交内容（未提交、未暂存、staged、unstaged）

## 执行步骤

### 1. 获取变更范围 + 优先级分类（新）

同时获取两类变更，明确区分：

```bash
# 已暂存（将进入下次提交）
git diff --cached --name-only
git diff --cached

# 所有未提交变更（含未暂存）
git diff HEAD --name-only
git diff HEAD
```

**按优先级分类处理**（大量文件时避免遗漏核心变更）：

| 优先级 | 文件类型 | 处理方式 |
|---|---|---|
| P0 | `utils/`、`composables/`、`plugins/`、`stores/`、`core/`、`services/` | 逐文件 diff 分析 |
| P1 | `pages/`、`views/`、`activity/`、构建配置、路由配置 | 逐文件 diff 分析 |
| P2 | `components/`、`widgets/`、`fragment/` | 关注接口/逻辑变更，纯重命名(R100)可跳过 |
| P3 | `styles/`、`assets/`、`tests/`、`docs/`、`__mocks__/` | 概要说明，不逐行分析 |

处理顺序：P0 → P1 → P2 → P3。当文件数 > 50+ 时，P3 可快速收敛。

- 若 staged 和 unstaged 都有内容，分别分类后分析
- 若暂存区为空，分析全部未提交变更
- 在报告开头标注两类变更的文件数量及优先级分布

### 2. 分析修改逻辑

- 识别文件、函数、组件、类的变化
- 中文描述修改意图（"将 X 替换为 Y"、"删除了 Z 功能"）
- 对删除代码特别关注：标记被删除的公共函数/接口/类

### 3. Bug 检测（主动扫描）

在 diff 中识别常见 Bug 模式，标记为 🔴。具体规则见 `lc-code-impact-core` skill 的「Bug 检测规则库」。

关键模式（主动扫描）：
- 属性当函数调用 `()` → 永远 truthy
- 未使用的导入 / 使用但未导入
- 参数签名不匹配
- 方法重命名后残留旧调用
- API 返回值解构变更
- 临时代码残留 (`// todo`、`// hack`、`// fixme`)
- 框架上下文问题（composable/hook 在错误生命周期）
- 类型不匹配

### 4. 删除/重命名验证（改进的 Grep 策略）

**当 diff 中有函数、组件、类、变量被删除或重命名时，执行改进的 grep：**

参见 `lc-code-impact-core` skill 的「改进的 Grep 策略」。核心改进：

**原问题**：逐个符号 grep（1000 符号 = 1000 次）、误报多、无法区分 import/call/declare

**改进方案**：
1. 收集所有被删除/重命名的公共符号
2. 一次性 grep（批量）
3. 智能过滤（区分 import/call/type/declare/comment）
4. 输出分类结果

```bash
# 示例：批量 grep + 过滤
git grep -n 'oldFunc\|newFunc\|deletedComponent' -- '*.vue' '*.ts' '*.js' | \
  grep -v node_modules | grep -v .nuxt | grep -v dist | \
  grep -v '^[^:]*:[^:]*:\s*//' | grep -v 'function\|const.*=' | \
  grep 'import\|call'
```

**结果分类**：
- 🔴 Import 残留 → 必须删除 import 语句
- 🔴 Call 残留 → 必须更新调用处
- ✓ Type 残留（TypeScript） → 确认类型定义是否同步
- 对 import 路径变更，确认新路径文件存在

### 5. 配置文件变更检测

当变更涉及配置文件时，需单独分析其全局影响。参见 `lc-code-impact-core` skill 的「配置文件关注点」。

**前端项目**：nuxt.config、vite.config、router.options、package.json、.env、tailwind.config、tsconfig.json

**Android 项目**：build.gradle、AndroidManifest.xml、proguard-rules.pro、gradle.properties

关注点：viewport 变更、编译选项、依赖版本、代理配置、权限声明等。

### 6. 行为变更与框架特定检查

#### 一般行为变更（主动扫描）

识别可能改变运行时行为的修改，标记为 🟡：

| 类型 | 说明 |
|---|---|
| **条件判断被移除/新增** | 某个 `if` 条件被去掉或增加，改变了代码执行路径 |
| **函数语义变更** | 函数名不变但内部逻辑改变（如判断范围收窄/扩大），需对比新旧实现列出行为差异 |
| **接口签名变更** | 参数增减、类型变更，调用方可能受影响 |
| **功能完全删除** | 某公共函数/模块/Activity 被移除，需确认无调用方 |
| **执行环境变更** | 原本仅在特定环境执行（客户端/服务端/特定线程），现在执行环境改变 |
| **API 调用方式变更** | 同步改异步、返回类型变更、请求方式变更 |
| **默认值变更** | 参数默认值改变可能影响未显式传参的调用方 |

#### Vue/Nuxt 特定检查

当项目涉及 Vue/Nuxt 时，补充以下检查（参见 `lc-code-impact-core` skill）：

- **Template 与 Script 同步**：@event 删除后，handler 函数是否也被删除
- **Props/Emits 一致性**：props 或 emits 删除时，是否还有调用方在使用
- **Composable 依赖关系**：被删除的 composable 有多少地方依赖
- **Pinia Store 改动**：store state/action/getter 删除时，页面引用是否失效
- **Slot 使用情况**：删除 `<slot />` 时，是否有父组件在使用
- **v-model 绑定**：删除 modelValue / update:modelValue 时，是否影响调用方

### 7. 过滤无风险项

以下变更直接跳过，不纳入行为变更或风险汇总：
- `package.json` 中仅 `version` 字段变更

### 8. 兼容性与风险评估

- 检查公共接口、Props/参数、导出函数/类的变化
- 评估修改范围（公共模块 vs 私有模块）
- 风险等级判定：
  - 🔴 **高**：影响公共接口/组件，可能破坏下游功能，或存在明确 Bug
  - 🟡 **中**：行为发生变化，需要确认是否有意为之
  - 🟢 **低**：局部私有逻辑修改，风险极小

## 输出报告（中文，扩展格式）

按 `lc-code-impact-core` skill 的「统一的输出格式（扩展版）」组织报告。

```markdown
## 📊 变更范围
- 已暂存（staged）：X 文件（P0: X, P1: X, P2: X, P3: X）| 修改: A 文件 | 新增: B 文件 | 删除: C 文件
- 未暂存（unstaged）：Y 文件（P0: Y, P1: Y, P2: Y, P3: Y）| 修改: A 文件 | 新增: B 文件 | 删除: C 文件

## 📈 改动统计
- 总行数变更: +XXX 行 -XXX 行
- 大文件改动（>500 行）: X 个 ⚠️
- 影响的公共模块: X 个

## 🔴 Bug（需修复）
- `文件:行号` — 问题描述 | grep 验证结果

## 🟡 行为变更（需确认）
- `文件:行号` — 变更描述 | 影响场景 | 新旧对比

## ⚙️ 配置变更
- `配置文件` — 变更内容 + 全局影响

## 🖼️ Vue/Nuxt 特定检查（如适用）
- template vs script 同步情况
- props/emits 改动的影响
- composable 依赖关系
- Pinia store 改动范围

## ⚠️ 临时代码
- `文件:行号` — todo/hack 描述

## 📝 修改逻辑摘要（按优先级）
### P0 核心逻辑变更
- **文件名**: 修改意图

### P1 页面/配置变更
- **文件名**: 修改意图

### P2/P3 其他变更
- **文件名**: 修改意图

## 📋 风险汇总

| 风险项 | 等级 | 文件:行号 | 说明 |
|---|---|---|---|
| 具体风险 | 🔴/🟡/🟢 | 文件:行号 | 简要说明 |

## 🚀 回滚难度评估
- **快速回滚**（<1 分钟）: git revert 即可
- **中等回滚**（1-5 分钟）: 需要清理残留导入、重新编译
- **困难回滚**（>5 分钟）: 涉及数据迁移、复杂依赖更新

[实际回滚难度: X，理由: ...]

## 🧪 测试建议

### 单元测试
- [ ] 相关单元测试数: X 个
- [ ] 需要覆盖的新逻辑: XX
- [ ] 已删除功能是否有测试: XX

### 集成测试
- [ ] 涉及的功能流程: XX
- [ ] 跨模块集成点: XX

### 边界/回归测试
- [ ] 需注意的边界情况: XX
- [ ] 原有功能不应受影响: XX

### 测试优先级
- **必须测**（P0）: XX
- **应该测**（P1）: XX
- **可选测**（P2）: XX

## ✅ 建议（按优先级排序）

### 🔴 必做（阻塞提交）
1. 具体建议

### 🟡 强烈建议（commit 前）
1. 具体建议

### 🟢 后续优化（可选）
1. 具体建议
```

**规则**：
- 报告应简洁清晰，每条问题一行
- 统计信息帮助评估改动规模
- 回滚难度评估帮助团队决策
- 测试建议有具体的场景和优先级
- Bug 优先级：P0 变更中的 Bug > P1 > P2/P3
