# Agent Skills 项目规则

## 编辑与运行边界

- 唯一编辑位置是本仓库的 `skill-lingchuan` 分支。
- 不直接修改 `~/project/project-agent/lingchuan-skill`、`~/.claude/skills` 或 `~/.agents/skills` 中的 Skill。
- 新建或更新 Skill 必须使用 `skill-creator`。
- 编辑仓库提交后，运行仓库只允许从 `editor/skill-lingchuan` fast-forward。
- 本机发布统一使用 `lc-skill-sync-lingchuan`，由它维护运行仓库、双端软链接和自动生成的 Codex manifest。
- 不向公开 `origin` 推送 `skill-lingchuan`。

## 运行 Skill 自动发现范围

自动化必须读取 `config/runtime-skill-scope.conf`，不得维护逐个 Skill 白名单。

当前规则：

- `prefix=lc-`：纳管所有 `lc-*` Skill。
- `prefix=fe-`：纳管所有 `fe-*` Skill。
- `exact=devops-workflow`：额外纳管名称完全等于 `devops-workflow` 的 Skill。

候选目录必须位于 `skills/` 下，并包含根级 `SKILL.md`，否则不得建立运行链接或写入 manifest。

## 命名维护

- 新建个人 Skill 默认使用 `lc-*`，无需修改范围配置。
- 新建前端共享 Skill 使用 `fe-*`，无需修改范围配置。
- `devops-workflow` 是无前缀的精确名称例外。
- 以后新增整个命名体系时增加一条 `prefix=<前缀>`。
- 以后只新增一个无前缀特例时增加一条 `exact=<完整名称>`。
- 不要为每个 `lc-*` 或 `fe-*` Skill 增加 `exact` 条目。
- 不要把本文件的前缀或精确名称规则复制进同步 Skill；自动化始终读取 `config/runtime-skill-scope.conf`。
