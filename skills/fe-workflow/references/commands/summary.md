# /fe-workflow summary — 前端交付清单

需求完成后输出结构化交付清单，供 PM/后端/测试对齐，同时作为发布前的自检依据。

## 命令格式

```
/fe-workflow summary [--feat=<id|name>]
```

- 不带 `--feat`：汇总当前流水线所有功能的交付清单
- 带 `--feat`：只输出指定功能的清单

## 执行步骤

### 1. 读取数据源

- progress.yaml（features 列表、files_changed、tasks）
- 每个功能的 spec「二、设计」章节（路由设计 + 接口与 Mock + 组件交互流程）
- verify-report.md（mock 状态、接口同步情况）

### 2. 生成交付清单

按以下三块输出（对应 devops-workflow-frontend.md 的前端 summary 格式）：

```markdown
# {pipeline-name} 前端交付清单 — {YYYY-MM-DD}

## 一、路由/页面清单

| routerName | path | 页面标题 | 文件 | 状态 |
|-----------|------|---------|------|------|
| im.upload-video | /im/upload-video/:tid | 上传视频 | src/views/im/UploadVideo.vue | 新增 |

## 二、消费接口清单

| Method | Path | 入参要点 | 出参要点 | mock 状态 |
|--------|------|---------|---------|---------|
| POST | mwp.kjs_im.upload.video | {tid, file} | {url, cover} | ✅ 已替换真实接口 |
| GET  | mwp.kjs_im.group.info   | {tid}        | {name, members} | ⚠️ mock，待 api-sync |

## 三、埋点清单

| 类型 | 事件/标题 | 触发时机 | 文件:行号 |
|------|---------|---------|---------|
| tjPageView | 上传视频 | onMounted | UploadVideo.vue:28 |
| 点击上报 | upload_confirm | 点击确认上传按钮 | UploadVideo.vue:85 |

## 四、待办事项

- [ ] {N} 个接口待 api-sync（见上表 ⚠️ 项）
- [ ] E2E 截图待补（`/fe-workflow e2e`）
```

### 3. 写入文件（可选）

若用户要求保存（或 `--save` 参数），写入 `docs/pipeline/{branch-name}/{pipeline-name}/summary.md`；否则只输出到对话。

## Guardrails

- mock 状态直接读 verify-report 或扫描 files_changed 中的 `// TODO(api-sync)` 标记
- 埋点扫描：在 files_changed 中 grep `tjPageView` / `tjClick`（或项目约定的埋点函数名）
- 不重复输出 verify-report 的问题清单；summary 只呈现交付物，不做质量评价
