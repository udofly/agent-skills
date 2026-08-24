# frontend overlay — /devops-workflow e2e（独立附加命令，不扩公司状态机）

> 由 `router.md` §4 路由。**E2E 是前端的附加验收命令，不是第 6 个阶段，不引入 `PENDING_E2E/E2E_DONE` 主状态，不参与 `next` 五阶段派发**——公司五阶段状态机保持原样。仅 frontend 且该需求阶段5已通过 / 已 COMPLETED 时可运行；capability 探测 Playwright 未就绪则整段跳过（记 `## E2E: skipped`），不阻塞。

## 命令

```
/devops-workflow e2e [需求ID[#里程碑]] [doc-path] [--yunxiao <目录ID|用例ID>]
```

- 省略需求 ID 按活动上下文解析（同公司命令惯例）；**多里程碑按 `需求ID[#里程碑]` 执行**（fix 5）。
- **多里程碑语义（fix 5）**：公司阶段5 按里程碑完成——**某里程碑阶段5 通过即可对该里程碑跑 E2E**（不必等整需求）；`.spec.ts` 始终落 Playwright `testDir`（见 §4），截图/运行报告/手工清单复用公司可选里程碑路径 `.task/milestones/{里程碑}/e2e/`；`## E2E` 按里程碑分节（`## E2E — {需求ID}#{里程碑}`），**不同里程碑不互相覆盖**。单里程碑运行产物落 `.task/e2e/`。
- 结果写对应 `progress.md` 的 `## E2E` 小节（Markdown）。失败记 `failed` + 提示人工，**绝不把 COMPLETED 改成不存在的新状态**。

## 1. 环境检测

```
按项目实际方式运行 Playwright（P1-4，不写死 npx、不自动下载）：`package.json` Playwright script > 项目包管理器 exec（按 lockfile：pnpm/yarn/npm）> 本地 `playwright.config.*`（根目录或 `tests/e2e`）
```
未就绪 → **生成手工验收清单 `.task/[milestones/{里程碑}/]e2e/manual-checklist.md`**（fix 4：按用例分流列可手工核对项——页面加载/路由跳转/表单提交/列表搜索等，逐条"预期 / 实际 / 结论"），progress.md `## E2E` 记 `skipped（环境未就绪，见 manual-checklist）` + 清单路径；并引导一次性接入（安装 Playwright + chromium；`playwright.config.ts` 模板只改 baseURL/webServer.command/timeout/设备四处：H5 用 Pixel 5、SSR timeout 120s、PC 用 Desktop Chrome）。

## 2. 测试依据（三模式自动判定）

| 优先级 | 条件 | 模式 | 用例来源 |
|--------|------|------|----------|
| ① | 带 `--yunxiao <ID>` 或配置了云效用例库且要求用例驱动 | C 云效用例驱动 | 云效 MCP |
| ② | 传入 `[doc-path]` | B 现有文档驱动 | 指定文档 |
| ③ | 该需求 design-consensus 存在 | A 需求+设计驱动 | 操作流程 + 路由/页面结构 |
| ④ | 自动发现测试要点文档 | B | `docs/**/*测试要点*.md` 等 |
| ⑤ | 都没有 | 兜底 | files_changed + 源码 |

> 模式C 云效链路：`get_current_organization_info`→`list_test_repos`→`list_testcase_directories`→`search_testcases`(directoryId 必填)→`get_testcase`；step→action、expected→assert、preCondition→beforeEach。开始前**回显判定的模式与用例来源**。
> **fix 4（显式 `--yunxiao` 但云效 MCP 不可用）**：capability 探测到云效 MCP 不可用时 → **停止本次 E2E、报告"云效能力不可用"，绝不静默改走 A/B**。只有**未显式传 `--yunxiao`** 时才按①~⑤自动降级到 A/B。

## 3. 用例分流（必做）

只为「✅ 可 E2E」生成，其余记报告说明原因，**禁止把不可自动化用例硬写成会误报的脆弱断言**：

| 标签 | 判定 | 处理 |
|------|------|------|
| ✅ 可 E2E | 页面加载/路由跳转/表单提交/列表搜索/可见 UI 断言 | 生成 `test()` |
| 🔒 需登录 | 受登录态保护页面 | 有 token fixture 则生成，否则 skipped |
| 🧩 需 mock | JSBridge/原生能力/三方回调 | 不生成，记报告 |
| ⬜ 不可 E2E | KeepAlive/IndexedDB/SSR 白盒断言 | 不生成，建议单测 |

## 4. 生成 + 执行 + 修复

- **spec 路径（fix 3）**：**优先读 `playwright.config.*` 的 `testDir`** 放 `{feat}.spec.ts`（否则测试脚本扫不到）；无 config 才用默认 `tests/e2e/specs/`。`{feat}` = 该需求短名/主页面名。
- **截图/运行报告路径（fix 3，统一）**：一律落 `.task/[milestones/{里程碑}/]e2e/`（截图在其下 `screenshots/{feat}/`），**不再用 `tests/e2e/results/`**，消除路径冲突、不与业务产物混。
- **产物分治（P1-5）**：`.spec.ts` 记入独立 `e2e_files_changed`（可提交，§5 持久化）；截图/报告落 `.task/[milestones/{里程碑}/]e2e/`（不提交业务源码）；**功能 `files_changed` 不变**，三者不混。
- 选择器 `getByRole>getByText>getByPlaceholder>getByTestId>CSS`，禁脆弱 XPath；等待用 `waitForLoadState/waitForResponse/toBeVisible/waitForURL`，**禁 `waitForTimeout`**；关键步骤必截图（`fullPage:true`）。
- 范围取该需求 `files_changed` → 只测本次改动涉及页面/路由。
- 执行按项目包管理器（见 router.md §8）；失败优先修测试代码，最多 3 轮；疑似功能 Bug 记报告附截图、不改源码。
- **功能 Bug 出口（P1-5）**：实现局部问题 → `/devops-workflow fix`；设计/需求问题 → `/devops-workflow rework`；修复后**重跑 e2e**；若已生成 summary，提示**重新生成 summary**。

## 5. 报告（progress.md `## E2E` 小节）

```markdown
## E2E — {需求ID}[#{里程碑}]
- 框架: Playwright　驱动: {A/B/C}　用例来源: {...}
- 分流: ✅{N} / 🔒{N} / 🧩{N} / ⬜{N}
- 结果: 用例 {N}，通过 {N}，失败 {N}（已修复 {M}）；截图 {N} 张
- e2e_files_changed: {生成的 .spec.ts 清单}    # fix 3：持久化，供人工按需提交
- 运行产物目录: .task/[milestones/{里程碑}/]e2e/   # 不含 testDir 下的 .spec.ts
- 失败/功能Bug: {清单 + 截图路径}　状态: {passed | failed（人工处理）| skipped（见 manual-checklist）}
```
