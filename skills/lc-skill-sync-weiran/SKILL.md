---
name: lc-skill-sync-weiran
description: 把凌川 Skill 运行仓库中的选定 Skill 单向转换并贡献到蔚然公司 agent-skills 仓库，支持漂移检查、工作区同步和独立贡献 PR。当用户说“同步蔚然skill”“同步公司skill”“skill同步到公司”“发公司skill PR”或“公司skill落后了”时使用。
---

# Skill 同步到公司仓库

运行仓库 `~/project/project-agent/lingchuan-skill/skills` 是已提交、已验证的同步来源。Skill 的实际修改只能在编辑仓库 `~/project/project-agent/agent-skills` 的 `feature/lc-skill-local` 分支完成，再 fast-forward 到运行仓库。

## 配置

映射表、来源和目标仓库配置都在 `sync-map.conf`：

- `SOURCE_ROOT`：运行仓库中的稳定 Skill 来源
- `TARGET_REPO` / `PR_REPO` / `FORK_OWNER` 等：公司仓库和 PR 参数
- `本地名 -> 公司名`：一行一个映射。**只有列在映射表里的 skill 会被同步**；调整公司命名改右边即可，新增同步项加一行。

**硬性边界：映射表外的 skill 一律不同步、不进提交。** 脚本只遍历映射表，`git add` 也只加映射表内的目标目录。

## 执行

```bash
bash ~/project/project-agent/lingchuan-skill/skills/lc-skill-sync-weiran/scripts/sync.sh --check
bash ~/project/project-agent/lingchuan-skill/skills/lc-skill-sync-weiran/scripts/sync.sh
bash ~/project/project-agent/lingchuan-skill/skills/lc-skill-sync-weiran/scripts/sync.sh --pr
```

同步时的重写：frontmatter `name` 改为公司名；正文里映射表内的所有本地名同步替换（交叉引用不会指向不存在的名字）。

`--pr` 全流程：校验编辑仓库工作区干净 → 基于 `upstream/main` 创建临时 worktree 和 `contrib/skills-<时间戳>` 分支 → 同步并只提交映射目录 → 推送到公开 fork → 创建 upstream PR → 删除临时 worktree。编辑仓库和运行仓库都不切分支。

## 使用本技能时的操作步骤

1. 先跑 `--check` 给用户看漂移情况（哪些 skill 有差异、差多少）
2. 用户确认后跑默认同步；**只有用户明确要求发 PR 时才跑 `--pr`**
3. 把脚本输出的 ⚠️ 警告和 PR 链接原样转告用户；脚本失败时把 stderr 原样给用户看，常见原因见下

## 警告与失败处理

- **⚠️ lc- 引用不在映射表中**：某个被同步的 skill 正文引用了未同步的本地 skill（如 `lc-doc-sync`）。公司库没有对应物，引用按原名保留。处理方式二选一：把被引用的 skill 也加入映射表，或在本地把该引用改成可选说明。
- **工作区不干净**：编辑仓库有未提交改动时脚本中止。不要替用户 commit 或 stash。
- **gh 未登录 / PR 创建失败**：分支此时已推送到 fork，把手动建 PR 的 compare 链接给用户：`https://github.com/<PR_REPO>/compare/main...<FORK_OWNER>:<分支名>`。
- **PR 被评审要求修改**：回编辑仓库的 `feature/lc-skill-local` 修改并提交，更新运行仓库后重新同步；不要直接修改运行仓库。
