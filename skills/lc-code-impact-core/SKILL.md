---
name: lc-code-impact-core
description: "Shared utilities and patterns for code impact analysis. This is a core skill used internally by lc-commit-impact-analysis and lc-branch-impact-analysis. Do not invoke directly; referenced by other skills."
---

# Code Impact Analysis Core Library

核心工具库，为 `lc-commit-impact-analysis` 和 `lc-branch-impact-analysis` 提供统一的 Bug 检测、grep 策略、输出格式等。

## 1. Bug 检测规则库（20+ 模式）

### 基础逻辑问题

| 模式 | 说明 | 示例 |
|---|---|---|
| **属性当函数调用** | boolean 属性后加 `()` 导致永远 truthy | `if (isEnabled())` 但 isEnabled 是 ref |
| **未使用的导入** | import 了但代码中未使用 | `import { unused }` 代码无引用 |
| **使用但未导入** | 代码中出现了未定义的符号 | 调用 `useRouter()` 未 import |
| **参数签名不匹配** | 函数改变参数，调用方未同步 | 函数删参但调用方仍传参 |
| **方法重命名后残留旧调用** | 删除/改名函数，仍有地方用旧名 | 删除 `format`，某处还在调用 `format()` |
| **API 返回值解构变更** | 返回结构改变，调用方解构方式未同步 | `{ data }` 改为 `Promise<T>`，解构未变 |
| **临时代码残留** | `// todo`、`// hack`、`// fixme`、`// temporary` | 提交前未清理 |
| **类型不匹配** | 参数/返回类型与调用方期望不一致 | 函数改为返回 `null`，调用方当作非 null 用 |
| **条件判断反向** | 逻辑取反后调用方未更新 | `if (!cond)` 改为 `if (cond)` |
| **注释掉的大块代码** | 被注释的整块逻辑（多行） | `/* const foo = bar()... */` 占 5+ 行 |

### Promise/异步问题

| 模式 | 说明 | 示例 |
|---|---|---|
| **同步改异步缺 await** | 函数从同步改异步，调用方未加 await | `const result = fn()` 改为 async，调用方未加 await |
| **删除 await 导致竞态** | 错误地删除了 await，导致异步行为改变 | `await fn()` 改为 `fn()`，后续代码依赖结果 |
| **忘记 return Promise** | async 函数中某个分支缺 return | `if (...) { fn(); }` 应该 `return fn()` |
| **Promise 链断裂** | .then() / .catch() 被删除或改变 | 删除了错误处理分支 |

### 响应式/引用问题（Vue/React）

| 模式 | 说明 | 示例 |
|---|---|---|
| **ref 改普通变量** | 从 ref/reactive 改为普通变量，失去响应性 | `const state = ref(0)` 改为 `const state = 0` |
| **引用改副本** | 从 return 引用改为 return 副本，破坏共享状态 | `return sharedState` 改为 `return {...sharedState}` |
| **失去响应性的修改** | 对 reactive 对象的深层属性赋值方式改变 | `obj.nested.value = x` 改为 `obj.nested = { value: x }` |
| **事件监听未清理** | addEventListener 没对应的 removeEventListener | 在 effect 中 addEventListener，cleanup 缺失 |

### Vue/Nuxt 特定问题

| 模式 | 说明 | 示例 |
|---|---|---|
| **框架生命周期错误** | composable/hook 在错误的生命周期或作用域调用 | 模块顶层调用 `useRoute()`（应在 setup 内） |
| **props/emits 不同步** | 删除了 props，但调用方仍在传参 | 组件删除了 prop，父组件未删除 `:prop=` |
| **slot 删除影响** | 删除了 slot，但父组件仍在使用 | `<slot />` 被删除，但有调用方传内容 |
| **v-model 双向绑定破坏** | 删除了 modelValue / update:modelValue，绑定失效 | `v-model` 相关代码被改动 |
| **Pinia store 变更** | state/action 被删除，页面引用未更新 | `useStore().count` 被删除 |

### 正则/字符串匹配问题

| 模式 | 说明 | 示例 |
|---|---|---|
| **正则范围改变** | 正则从宽松改为严格（或反之），导致匹配逻辑改变 | `includes('h5-')` 改为 `startsWith('h5-native')`，范围收窄 |
| **字符串替换逻辑变更** | 替换方式改变，导致替换效果不同 | `replace(old, new)` 改为 `replaceAll()`，可能重复替换 |
| **大小写敏感性改变** | 从忽略大小写改为大小写敏感（或反之） | `toLowerCase() === 'abc'` 改为直接比较 'ABC' |

### 其他常见问题

| 模式 | 说明 | 示例 |
|---|---|---|
| **默认值被删除** | 参数默认值改变，调用方未显式传参会受影响 | `fn(x = 'default')` 改为 `fn(x)` 无默认值 |
| **HTML 属性/class 删除** | 删除了 key / id / class，导致渲染/样式问题 | 删除了 `:key` 导致列表渲染错乱 |
| **常量引用变更** | 常量被删除/改名，但仍有地方引用 | 删除 `const MAX = 100`，但某处 `if (x > MAX)` |

---

## 2. 改进的 Grep 策略（精准版）

### 问题与解决

当前：逐个符号执行 grep（1000 符号 = 1000 次）  
改进：批量 grep + 精准过滤（覆盖 re-export、type-only import 等）

**关键步骤：**

```bash
# 1. 收集被删除/重命名的公共符号
# 2. 一次性批量 grep（而非逐个）
symbols="oldFunc|newFunc|deletedComponent"
git grep -n "$symbols" -- '*.vue' '*.ts' '*.js' '*.jsx' '*.tsx' | \
  grep -v node_modules | grep -v .nuxt | grep -v dist | grep -v build

# 3. 精准过滤（区分以下情况）
```

### 精准过滤的规则

**需要关注的（❌ 残留引用）**：
```regex
import\s+(\{.*\}|\*|[a-zA-Z_])\s+from.*$symbol  # import 导入
export\s+(\{.*\}|\*|[a-zA-Z_])\s+from.*$symbol  # re-export 再导出
import type\s+(\{.*\}|\*|[a-zA-Z_])\s+from      # TypeScript type-only import
const\s+\w+\s*=\s*await?\s*import\(              # 动态导入
$symbol\s*\(                                      # 函数调用
\b$symbol\[                                       # 对象/数组访问
\b$symbol\.                                       # 属性访问
instanceof\s+$symbol                              # instanceof 检查
typeof\s+$symbol                                  # typeof 检查
catch\s*\(\s*$symbol\s*\)                        # catch 参数
```

**可以忽略的（✓ 无需关注）**：
```regex
^\s*\/\/.*$symbol                                 # 注释行
^\s*\/\*.*\*\/.*$symbol                          # 多行注释
(function|const|let|var|class|interface|type)\s+$symbol  # 声明点
export\s+(function|const|class|interface|type)\s+$symbol  # 导出声明点
import.*$symbol.*from\s+['"]node_modules         # node_modules 中的引用
```

### 执行示例

```bash
# 假设删除了 useFormHelper composable

symbols="useFormHelper"

# 第 1 步：批量 grep
results=$(git grep -n "useFormHelper" -- '*.vue' '*.ts')

# 第 2 步：智能过滤（伪代码）
for line in results:
  if line matches "import.*useFormHelper.*from":
    # 🔴 需要删除 import 语句
    print "残留导入: $line"
  
  elif line matches "export.*useFormHelper.*from":
    # 🔴 需要删除 re-export 语句
    print "残留再导出: $line"
  
  elif line matches "import type.*useFormHelper":
    # 🔴 需要删除 type 导入
    print "残留类型导入: $line"
  
  elif line matches "useFormHelper\s*\(":
    # 🔴 需要更新调用方
    print "残留函数调用: $line"
  
  elif line matches "function useFormHelper|const useFormHelper =":
    # ✓ 这是定义点，忽略
    continue
  
  elif line starts with "//":
    # ✓ 这是注释，忽略
    continue
  
  else:
    # 🟡 人工检查
    print "需要人工确认: $line"

# 第 3 步：输出分类
echo "🔴 残留导入（必须删除）：X 处"
echo "🔴 残留调用（必须更新）：X 处"
echo "🟡 需要人工确认：X 处"
```

### 优化收益

| 指标 | 改进 |
|---|---|
| **性能** | 从 N 次 grep → 1 次 grep，快 10-100x |
| **误报率** | 区分 import/call/declare/comment，精准度 95%+ |
| **覆盖范围** | 处理 re-export、type-only import、动态导入等边界情况 |
| **可维护性** | 规则清晰，容易扩展新的检查项 |

---

## 3. 统一的输出格式（扩展版）

### 标准报告模板

```markdown
## 📊 变更范围
- 修改: X 文件（+XXX 行 -XXX 行）
- 新增: X 文件（+XXX 行）
- 删除: X 文件（-XXX 行）
- 重命名: X 文件
- 涉及模块数: X 个

## 📈 改动统计
- 总行数变更: +XXX -XXX
- 大文件改动（>500 行）: X 个 ⚠️
- 影响的公共接口/模块: X 个

## 🔴 Bug（需修复）
- `文件:行号` — 问题 | grep 验证结果

## 🟡 行为变更（需确认）
- `文件:行号` — 变更描述 | 影响场景 | 新旧对比

## ⚙️ 配置变更
- `配置文件` — 变更内容 + 全局影响 + 是否影响 CI/CD

## 🖼️ Vue/Nuxt 特定检查（如适用）
- template 变更是否对应 script 改动
- props/emits 删除是否影响调用方
- composable 依赖关系是否完整
- Pinia store 改动范围

## ⚠️ 临时代码
- `文件:行号` — todo/hack 描述

## 📋 风险汇总
| 风险项 | 等级 | 文件:行号 | 说明 |
|---|---|---|---|
| 具体风险 | 🔴/🟡/🟢 | 文件:行号 | 简要说明 |

## 🚀 回滚难度评估
- **快速回滚**（<1 分钟）: git revert 即可
- **中等回滚**（1-5 分钟）: 需要清理残留导入、重新编译
- **困难回滚**（>5 分钟）: 涉及数据迁移、依赖更新等

[实际回滚难度: 说明理由]

## 🧪 测试建议

### 单元测试
- [ ] 相关单元测试数: X 个
- [ ] 需要覆盖的新逻辑: XX
- [ ] 已删除的功能测试: XX 需补全

### 集成测试
- [ ] 涉及的功能流程: XX
- [ ] 跨模块集成点: XX

### 边界/回归测试
- [ ] 需注意的边界情况: XX
- [ ] 原有功能不应受影响的地方: XX
- [ ] 性能对标（如 bundle 大小）: XX

### 测试优先级
- **必须测**（P0）: XX 核心路径
- **应该测**（P1）: XX 相关功能
- **可选测**（P2）: XX 外围场景

## ✅ 建议（按优先级排序）

### 🔴 必做（阻塞提交）
1. 具体建议 1
2. 具体建议 2

### 🟡 强烈建议（commit 前）
1. 具体建议 1
2. 具体建议 2

### 🟢 后续优化（可选）
1. 具体建议 1
2. 具体建议 2
```

### 风险等级标准

| 等级 | 标准 |
|---|---|
| 🔴 **高** | 影响公共接口、可能破坏下游功能、明确 Bug |
| 🟡 **中** | 行为改变、需确认意图、包含临时代码 |
| 🟢 **低** | 私有逻辑修改、纯样式/文档变更 |

---

## 4. 优先级分类（commit-impact 专用）

| P0 | P1 | P2 | P3 |
|---|---|---|---|
| `utils/`、`composables/`、`plugins/`、`stores/`、`core/`、`services/` | `pages/`、`views/`、`activity/`、构建/路由配置 | `components/`、`widgets/`、`fragment/` | `styles/`、`assets/`、`tests/`、`docs/` |
| 逐文件分析 | 逐文件分析 | 关注接口/逻辑 | 概要说明 |

---

## 5. 框架特定的检查项

### Vue/Nuxt 特定问题

#### Template 与 Script 同步
```vue
<!-- 问题场景 -->
<!-- template 中删除了 @click 处理器 -->
<button @click="handleClick" />

<!-- 但 script 中 handleClick 函数仍存在 -->
<script setup>
function handleClick() { ... }  // ❌ 未使用的函数
</script>

<!-- 反向：script 删除了函数，template 仍在调用 -->
```

**检查方法**：
- 当 template 中的 v-on:event / @event 被删除时，对应的 handler 函数是否也被删除
- 当 handler 函数被删除时，是否还有 template 在引用

#### Props 和 Emits 的一致性
```vue
<!-- 问题场景 -->
<!-- 父组件传递 prop -->
<Child :itemId="123" />

<!-- 子组件删除了 prop 定义 -->
<script setup>
// ❌ itemId 被删除了
// const props = defineProps(['itemId'])
</script>
```

**检查方法**：
- props 或 emits 被删除时，是否还有调用方在使用
- 使用改进的 grep 策略检查调用方

#### Composable 依赖关系
```javascript
// 问题场景
// composable-a 依赖 composable-b
import { useB } from './composableB'

export function useA() {
  const b = useB()  // ❌ 如果 composable-b 被删除，这会报错
  return { ...b }
}
```

**检查方法**：
- 当 composable 被删除时，检查有多少其他 composable 依赖它
- 关键词：`import.*from.*composable` + grep 验证

#### Pinia Store 的改动
```javascript
// 问题场景
// store 中删除了某个 action / state

// store/user.ts
export const useUserStore = defineStore('user', () => {
  // const userId = ref(0)  ❌ 被删除了
  const login = () => { ... }
  return { login }
})

// pages/profile.vue
const userStore = useUserStore()
const id = userStore.userId  // ❌ 运行时错误
```

**检查方法**：
- store 中的 state / action / getter 被删除时，检查 pages/components 中的引用
- 关键词：`useXxxStore().\w+` → grep 验证

#### Slot 的使用情况
```vue
<!-- 问题场景 -->
<!-- 子组件删除了 slot -->
<template>
  <div>
    <!-- <slot /> 被删除了 -->
  </div>
</template>

<!-- 父组件仍在使用 -->
<Child>
  <p>这是 slot 内容</p>  ❌ 现在不会被渲染
</Child>
```

**检查方法**：
- 当 `<slot />` / `<slot name="xxx" />` 被删除时，grep 检查有多少父组件在使用这个 slot

#### v-model 的删除影响
```vue
<!-- 问题场景 -->
<!-- 子组件删除了 v-model 支持 -->
<script setup>
// const modelValue = defineProps(['modelValue'])
// const emit = defineEmits(['update:modelValue'])
</script>

<!-- 父组件仍在使用 -->
<Child v-model="count" />  ❌ v-model 绑定失效
```

**检查方法**：
- 检查 defineProps(['modelValue']) 是否被删除
- 检查 emit('update:modelValue') 是否被删除
- grep 验证调用方的 v-model 使用

### Android 特定问题

#### Activity/Fragment 的声明与注册
- AndroidManifest.xml 中是否删除了对应的声明
- Navigation graph 中的路由是否失效
- Intent filter 是否需要更新

#### 权限的添加/删除
- 新增功能需要新权限吗
- 删除功能是否可以移除权限（编译大小优化）

---

## 6. 配置文件关注点

### 前端配置

| 配置文件 | 关注点 | 风险等级 |
|---|---|---|
| `nuxt.config.ts` / `vite.config.ts` | experimental 选项、构建参数、代理配置 | 🔴 高 |
| `router.options.ts` / 路由定义 | 路由被删除、新路由冲突、自动路由配置 | 🔴 高 |
| `package.json` | 依赖版本（不只是锁定文件）、scripts 变更 | 🟡 中 |
| `.env.*` | 运行时变量删除/添加 | 🟡 中 |
| `tsconfig.json` | strict 模式、paths 别名变更 | 🟡 中 |
| `.eslintrc` / `.prettierrc` | 规则变更（可能导致 CI 失败） | 🟡 中 |
| `tailwind.config.js` | 样式类删除、配置变更 | 🟢 低 |
| `.gitignore` | 新增忽略可能导致误提交 | 🟡 中 |

### Android 配置

| 配置文件 | 关注点 | 风险等级 |
|---|---|---|
| `build.gradle` / `build.gradle.kts` | minSdk/targetSdk、依赖版本 | 🔴 高 |
| `AndroidManifest.xml` | Activity/权限/intent-filter 删除 | 🔴 高 |
| `proguard-rules.pro` | 混淆规则变更 | 🔴 高 |
| `gradle.properties` | 编译参数变更 | 🟡 中 |

---

## 使用指南

**lc-commit-impact-analysis 中：**
1. 按 P0/P1/P2/P3 分类（新增）
2. 对 P0/P1 应用 Bug 检测规则库
3. 对删除/重命名符号用改进的 grep 策略
4. 按统一的输出格式组织报告

**lc-branch-impact-analysis 中：**
1. 按 P0/P1/P2/P3 分类
2. 应用 Bug 检测规则库
3. 应用改进的 grep 策略
4. 补充业务隔离评估
5. 按统一的输出格式组织报告
