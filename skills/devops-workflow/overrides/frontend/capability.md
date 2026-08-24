# frontend override — 依赖能力探测与降级

> profile=frontend 时探测依赖能力。**分两类（P0-7）**：**稳定能力**（规则链 / 架构来源，`start` 探测后存量复用）+ **易变能力**（agent-tier / MCP / Playwright / 浏览器，**每次相关命令或角色派发前重探**——跨会话 Claude↔Codex 环境会变，start 的定档不能当永久事实）。结果写 `progress.md` 的 `## capability` 区（含 `probed-at` 时间戳）。**核心原则：把"缺依赖就拒跑"改为"探测→选最佳可用档→降级并留痕，绝不 blocking"（唯一 blocking 是 profile 未定）。**

## 1. OMC agent 降级阶梯（替换 preflight 的 `omc-active` blocking）

角色表有则用之、无则退化。**隔离在 T1/T2 由"全新上下文子代理"保证；T3 无子代理时，隔离改由"人工/外部审查门"保证——绝不允许主线程自审冒充隔离。** 三态裁决、修复者只改已采纳项、审查者只读等治理规则**任何档都不降级**。

| 档 | 探测条件 | 编码 | 审查(CR/验收) | 修复 | 隔离结论 |
|---|---|---|---|---|---|
| **T1 OMC 完整** | 可用 agent 列表含 `oh-my-claudecode:executor` 等 | 具名 `executor`/`team` | 具名 `code-reviewer`/`verifier`（只读） | 另一 `executor` | 完整隔离 |
| **T2 有子代理无 OMC** | 有 Task/通用子代理能力，但无具名 OMC 角色 | 通用子代理（读写） | **通用只读审查子代理**（全新上下文、只产清单不改码） | 另一通用子代理（全新上下文） | 完整隔离 |
| **T3 无子代理** | 只能主线程 | 主线程可编码 | **等待人工 / 外部审查**（**不**主线程自审、**不声称隔离保持**） | 人工裁决后主线程改已采纳项 | **无上下文隔离，靠人工门补** |

- 优先级 T1 > T2 > T3。降到 T2/T3 在 capability 区写明档位与「隔离结论」；**T3 明确写"CR/验收待人工，主线程不得自审通过"**，绝不写"隔离保持"。
- **T3 外部审查恢复协议（P0-8）**：报告落盘位、用户提交后如何回写公司状态并进 `PENDING_CR_REVIEW`/`PENDING_ACCEPT_REVIEW`、三态裁决续接——见 `router.md` §7。T3 的"等待外部审查"**不是业务 BLOCKED**，不可混标。
- **agent-tier 每次派发前重探（P0-7）**：跨会话可能从 T1 变 T3（反之亦然）；派 agent 前先确认该档执行者当前真的可用，不拿存量当准。
- `critic`（plan 齐全性校验）、`writer`（summary）、`ralph`（汇总设计）同理：有则用，无则由主流程/通用子代理承担（不涉及编码/审查隔离，主流程可做）。
- **审查者永远只读**：`verifier`/CR 子代理只产问题清单，**绝不 Edit 代码**；Lint `--fix` 与白名单机械修复归**编码 DoD**（编码阶段）或**裁决后的独立修复 executor**，验收环节 verifier 不改码。
- **不变**：无论哪档，三态裁决人工门、修复者只改已采纳项、防卡死四步、approve 铁律照旧。

## 2. 规则链降级（替换 preflight 的 `rules-dir` blocking + 替换 `.claude/rules` 验收基线）

按顺序探测，取第一个命中作为"规则链"：

```
1. 编码规范 skill（fe-*/lc-*）——按 SKILL 映射/项目 CLAUDE.md/config 解析；阻断式前置：编码前必须实际产生一次 Skill call
2. package.json scripts 的 lint / test / type-check（如 vue-tsc）
3. 项目 CLAUDE.md / AGENTS.md 的编码与测试约定
4. 都没有 → 降级：优先仍按项目 package scripts + lockfile 推断的包管理器执行 lint/test/type-check；**确实无项目脚本且无本地工具时（P1-9）：不执行虚构命令、不临时安装依赖**，标该项 `unavailable` + 输出**手工验收项清单**让人工核，
   在 progress.md degradation 区写「无项目规则源与本地工具，转手工验收」，不 block
```

- arch-rules / `.claude/rules/` 从 **blocking 前置** 降为规则链的一环：存在就用，不存在不拒跑。
- **编码规范 skill 的阻断式前置保留**（前端质量关键）：即使降级也要求编码前实际调用一次规范 skill；连规范 skill 都无 → 降到第 2/3/4 档并留痕。

## 3. 架构链降级（替换 arch-analyzer 硬产出）

```
1. 有前端架构信息（路由表/组件树/store 结构/相似页面）→ 直接读为分析基础
2. 部分缺失 → 对缺失范围即时轻扫（读路由配置 + 相似模块代码，不强制产完整架构文档）
3. 完全没有 → 降级：stage-2 分析基于代码直读 + 讨论文档，
   在 progress.md degradation 区写「无架构文档，基于代码直读分析」，不 block
```

## 4. E2E 能力探测（决定阶段5 后是否提供可选 E2E 阶段）

```
探测顺序（P1-4，不写死 npx、不自动下载）：`package.json` 的 Playwright script > 项目包管理器 exec（按 lockfile：pnpm/yarn/npm）> 检测本地 `playwright.config.*`（可能在根目录或 `tests/e2e`）> 无则标 skipped。**不为探测临时下载 Playwright。**
- 就绪 → 阶段5 验收 PASSED 后可跑**独立命令** `/devops-workflow e2e`（见 e2e.md，不改五阶段状态）
- 未就绪 → 降级为手工验收清单，capability 区标注「E2E 未就绪，跳过」；用户单独跑时按 e2e 环境接入引导
云效 MCP（E2E 模式C 用例驱动）：探测到可用；**显式 `--yunxiao` 但不可用 → 停止本次 E2E、报"云效能力不可用"，绝不静默降 A/B（见 e2e.md fix 4）**；未显式传 `--yunxiao` 才自动降 A/B
Apifox MCP（可选，接口定义源）：探测到则取真实接口，否则走 mock + 人工联调
E2E 环境（Playwright）不可用：生成 `.task/[milestones/{里程碑}/]e2e/manual-checklist.md` 手工验收清单 + progress.md 记路径（见 e2e.md §1）
```

## 5. capability 报告（写入 progress.md 顶部）

```markdown
## capability
- probed-at: {ISO 时间}   # P0-7：最近一次探测，非永久事实；易变项每次派发前重探
- profile: frontend
- agent-tier: {T1|T2|T3}（易变，每次重探）
- rules-source: {命中的规则链，如 fe-kejinshou-h5-nuxt skill + package.json(lint,test)}
- arch-source: {已有 | degraded(代码直读)}
- e2e: {playwright available | none(降级手工验收)}
- 云效/Apifox: {available|none}

## degradation（无降级时省略）
- {逐条列出：如 "OMC 未加载(T2)：CR/验收用通用只读子代理，完整隔离" 或 "无子代理(T3)：CR/验收待人工审查，主线程不自审通过"}
```

- 降级项**同时**在收尾验收报告里复述，交付时人可见。
- **唯一 blocking**：`.workflow-profile` 未定且探测不出 → 停下来问用户，其余一律降级不停。
