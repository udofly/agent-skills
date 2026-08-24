# frontend override — /devops-workflow summary 前端交付清单

> profile=frontend 时：**沿用 `references/commands/summary.md` 的流程**——建议阶段5 验收通过后执行、起一个只读执行者（按 capability agent-tier：writer/document-specialist 或通用只读子代理）合成清单、子代理返回后主 Agent 必须呈现计数摘要 + 文件路径（不静默）、多里程碑各出一份——**只替换交付物三块的内容与模板**（后端 DDL/队列/API → 前端 路由页面/消费接口/埋点）。

## 交付物三块（替换 DDL / 队列 / API）

写入 `.task/[milestones/{里程碑}/]change-manifest.md`：

```markdown
# {需求ID}[#{里程碑}] — 前端交付清单
- 涉及页面: {页面/模块列表}
- 生成时间: {YYYY-MM-DD}

## 一、路由 / 页面清单（给 PM / 测试）
| routerName | path | 页面标题 | 组件文件 | 新增/改动 |
|-----------|------|---------|---------|----------|
| im.upload-video | /im/upload-video/:tid | 上传视频 | src/views/im/UploadVideo.vue | 新增 |
> 无新增/变更路由时写「本次无路由变更」。

## 二、消费接口清单（给后端）
| Method | Path | 入参要点 | 出参要点 | mock 状态 |
|--------|------|---------|---------|----------|
| POST | mwp.kjs_im.upload.video | {tid, file} | {url, cover} | ✅ 已替换真实接口 |
| GET  | mwp.kjs_im.group.info   | {tid}        | {name, members} | ⚠️ mock，待人工接口联调 |
> 无接口变更时写「本次无接口变更」。

## 三、埋点清单（给数据 / PM）
| 类型 | 事件/标题 | 触发时机 | 文件:行号 |
|------|---------|---------|----------|
| tjPageView | 上传视频 | onMounted | UploadVideo.vue:28 |
| 点击上报 | upload_confirm | 点击确认上传按钮 | UploadVideo.vue:85 |
> 无埋点时写「本次无埋点」。

## 四、待办
- [ ] {N} 个接口待人工联调/替换真实接口（见上表 ⚠️ 项）
- [ ] E2E 截图待补（如未跑 `/devops-workflow e2e`）
```

## 数据来源（交叉核对，以实际代码为准）

- 本需求 dev-tasks 改动摘要 + design-consensus 前端契约节 + files_changed
- 实际代码：项目路由配置文件（routerName + path，**文件路径 ≠ URL，以路由配置为准**）、请求层/API 定义、页面/组件
- mock 状态：扫描 files_changed 中的 `// TODO(api-sync)` 标记
- 埋点：在 files_changed 中 grep 项目埋点函数名（如 `tjPageView`/`tjClick`）

## 执行者提示要点（替换后端 writer prompt 的 DDL/队列/API 段）

> 受众是 PM / 后端 / 测试，不关心代码实现细节（组件名、方法名、中间件）。
> 一、路由/页面：逐条 routerName + path + 页面标题 + 组件文件 + 新增/改动。
> 二、消费接口：逐接口 Method + Path + 入参(字段+类型+必填) + 出参要点 + mock 状态。
> 三、埋点：逐条 类型 + 事件/标题 + 触发时机 + 文件:行号。
> 格式 Markdown，简洁可直接交付；不展开业务流程、不含代码位置以外的实现细节。
