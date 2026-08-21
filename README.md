# Agent Skills

Claude Code 与 Codex 共用的本机 Skill 管理仓库。

本项目采用“编辑仓库 + 运行仓库”分离模式：只在本仓库修改和提交 Skill，再将已提交内容快进到只读运行仓库。Claude Code 与 Codex 通过软链接读取同一份运行内容。

## 架构

~~~text
公开公司仓库 weiran-tech/skills
              │ upstream/main
              ▼
编辑仓库 ~/project/project-agent/agent-skills
└── skill-lingchuan
    └── 唯一可修改、提交、合并的位置
              │
              │ fetch editor
              │ merge --ff-only
              ▼
运行仓库 ~/project/project-agent/lingchuan-skill
└── skill-lingchuan
    └── 只读运行副本
              │
              ├── ~/.claude/skills/<name>
              └── ~/.agents/skills/<name>
~~~

| 项目 | 当前配置 |
|---|---|
| 编辑仓库 | ~/project/project-agent/agent-skills |
| 编辑分支 | skill-lingchuan |
| 运行仓库 | ~/project/project-agent/lingchuan-skill |
| 运行分支 | skill-lingchuan |
| 公司远程 | upstream → weiran-tech/skills |
| 公开 Fork | origin → udofly/agent-skills |
| Claude 入口 | ~/.claude/skills |
| Codex 入口 | ~/.agents/skills |
| Codex 自有清单 | ~/.codex/skills-manifest.md |

## 自动纳管规则

运行 Skill 的选择规则只有一份：

~~~text
config/runtime-skill-scope.conf
~~~

当前内容：

~~~text
prefix=lc-
prefix=fe-
exact=devops-workflow
~~~

自动化只纳管 `skills/` 下包含根级 `SKILL.md`，并且满足下列任一条件的目录：

- 目录名以 `lc-` 开头。
- 目录名以 `fe-` 开头。
- 目录名完全等于 `devops-workflow`。

这不是逐个 Skill 白名单。以后新增任意 `lc-*` 或 `fe-*` Skill 都不需要修改配置；只有引入新的前缀体系，或增加新的无前缀特例时才更新该文件。

`devops-workflow` 当前在 `~/.agents/skills` 仍有一份与编辑仓库不同的实体目录。在完成内容差异确认和备份前，不自动覆盖该目录。

skill-lingchuan 只保存在本机，不推送到公开 origin。公开 Fork 只用于经过审核的 contrib/* 公司贡献分支。

## 为什么分离编辑和运行仓库

编辑仓库需要合并 upstream、解决冲突或准备贡献分支。如果 Claude/Codex 直接读取编辑仓库，切换分支时 Skill 内容会随之变化。

运行仓库只接受 fast-forward，因此：

- Claude 与 Codex 始终读取稳定、已提交的内容。
- 编辑仓库可以安全处理分支和冲突。
- 未提交修改不会影响正在运行的 Skill。
- 运行仓库禁止 commit、push 和 rebase。
- Claude 与 Codex 无需分别复制或维护 Skill。

## 当前纳管 Skill

共 18 个：

~~~text
前端与页面
  fe-workflow
  fe-backend-page
  fe-kr36-ui-guide
  lc-html-css-seo-optimizer
  lc-mobile-pc-adaptive
  lc-seo-page-rewrite

项目规范
  lc-kejinshou-android
  lc-kejinshou-h5-nuxt
  lc-kejinshou-h5-vue
  lc-mp-taobao

分析与检查
  lc-branch-impact-analysis
  lc-branch-ui-fix
  lc-code-impact-core
  lc-commit-check
  lc-commit-impact-analysis

流程与维护
  lc-checkpoint
  lc-doc-sync
  lc-skill-sync
~~~

后台页面和 kr36-ui 规范统一使用 fe-backend-page、fe-kr36-ui-guide，不保留对应的 lc-* 重复副本。

仓库中的其他 upstream Skill 不会自动进入 Claude/Codex 的个人运行入口。

## 日常使用

直接向 Claude 或 Codex 描述任务即可：

~~~text
“做一个后台管理列表页”
→ fe-backend-page + fe-kr36-ui-guide

“分析当前未提交改动”
→ lc-commit-impact-analysis

“开始前端开发流水线”
→ fe-workflow
~~~

普通调用 Skill 不会修改仓库、执行同步或产生公开 push。

## 修改并同步个人 Skill

### 1. 在编辑仓库修改

~~~bash
cd ~/project/project-agent/agent-skills
git status --short --branch
~~~

确认当前分支为 skill-lingchuan。

新建或更新 Skill 必须使用 skill-creator。提交时只暂存本次 Skill：

~~~bash
git add -- skills/<skill-name>
git diff --cached --check
git diff --cached --stat
git commit -m "<提交说明>"
~~~

禁止推送个人集成分支：

~~~bash
git push origin skill-lingchuan
~~~

### 2. 快进运行仓库

~~~bash
git -C ~/project/project-agent/lingchuan-skill status --short --branch
git -C ~/project/project-agent/lingchuan-skill fetch editor skill-lingchuan
git -C ~/project/project-agent/lingchuan-skill merge --ff-only editor/skill-lingchuan
~~~

更新成功后，Claude 与 Codex 会同时读取新内容，不需要再次复制。

新增、删除、改名或修改 Skill 的 name/description 后，建议重新启动 Claude Code 与 Codex，刷新 Skill 清单缓存。

如果 fast-forward 失败，应回编辑仓库检查历史；不要在运行仓库解决冲突或 rebase。

## 合并公司更新

只在编辑仓库执行：

~~~bash
cd ~/project/project-agent/agent-skills
git status --short --branch
git fetch upstream main
git merge upstream/main
~~~

规则：

- 合并前工作区必须干净。
- 使用 merge，不使用 rebase 重写 skill-lingchuan 历史。
- 冲突只在编辑仓库解决。
- 合并并提交后，再快进运行仓库。
- 运行仓库不直接合并 upstream。

~~~text
upstream/main
    ↓ fetch + merge
agent-skills/skill-lingchuan
    ↓ merge --ff-only
lingchuan-skill/skill-lingchuan
    ↓
Claude Code + Codex
~~~

## 向公司贡献

贡献工具位于：

~~~text
skills/lc-skill-sync/
├── SKILL.md
├── README.md
├── sync-map.conf
└── scripts/sync.sh
~~~

当前贡献白名单：

~~~text
fe-workflow -> fe-workflow
~~~

需要贡献其他 Skill 时，先审核内容，再加入 sync-map.conf。映射表外的 Skill 不会进入贡献提交。

### 检查本地映射

~~~bash
bash ~/project/project-agent/lingchuan-skill/skills/lc-skill-sync/scripts/sync.sh --check
~~~

当前 --check 比较运行仓库与编辑仓库当前工作区，不等同于检查远程 upstream/main。

检查与公司基准的差异：

~~~bash
git -C ~/project/project-agent/agent-skills fetch upstream main
git -C ~/project/project-agent/agent-skills diff upstream/main -- skills/<skill-name>
~~~

### 创建公司 PR

只有明确决定公开贡献时才执行：

~~~bash
bash ~/project/project-agent/lingchuan-skill/skills/lc-skill-sync/scripts/sync.sh --pr
~~~

脚本会基于 upstream/main 创建临时 worktree 和 contrib/skills-<时间戳> 分支，只提交映射表中的 Skill，推送到公开 origin 并创建 upstream PR，完成后清理临时 worktree。

不要贡献包含凭据、项目隐私、本机状态或个人专属信息的 Skill。

## 新增、删除与改名

除编辑仓库中的 Skill 文件外，还要同步维护：

- ~/.claude/skills/<name> 软链接。
- ~/.agents/skills/<name> 软链接。
- ~/.codex/skills-manifest.md。
- Skill 之间的依赖引用。
- skills/lc-skill-sync/sync-map.conf。
- 本 README 和相关说明文档。

运行范围本身不按 Skill 逐项维护：`lc-*`、`fe-*` 会自动匹配，`devops-workflow` 通过精确名称匹配。

改名按“建立新名称、切换引用、删除旧名称”处理。完成后检查断链并重启 Claude Code 与 Codex。

## 安全规则

禁止：

- 直接修改 ~/.claude/skills、~/.agents/skills 或 lingchuan-skill 中的 Skill。
- 在运行仓库 commit、push 或 rebase。
- 向公开 origin 推送 skill-lingchuan。
- 使用无范围的 git add . 或 git add -A 暂存个人 Skill。
- 未审核内容就执行 lc-skill-sync --pr。
- 将凭据、日志、会话、缓存、.omc/state 或评测工作区加入 Skill。

允许：

- 在 agent-skills/skill-lingchuan 修改并本地提交。
- 在编辑仓库合并 upstream/main。
- 运行仓库从 editor/skill-lingchuan fast-forward。
- 使用临时 contrib/* 分支贡献已审核 Skill。

## 状态检查

~~~bash
git -C ~/project/project-agent/agent-skills status --short --branch
git -C ~/project/project-agent/agent-skills log -1 --oneline
git -C ~/project/project-agent/lingchuan-skill status --short --branch
git -C ~/project/project-agent/lingchuan-skill log -1 --oneline
~~~

预期两个仓库都在 skill-lingchuan、工作区干净、HEAD 一致。

检查断链：

~~~bash
find ~/.claude/skills -maxdepth 1 -mindepth 1 -type l ! -exec test -e {} \; -print
find ~/.agents/skills -maxdepth 1 -mindepth 1 -type l ! -exec test -e {} \; -print
~~~

对白名单 Skill 而言，预期无输出。

## 相关文档与备份

详细文档：

~~~text
~/Claude与Codex配置同步操作指南.md
~/Claude与Codex Skill当前使用与同步说明.md
~~~

备份：

~~~text
~/.claude/skills-backup/20260821-163447/
~/.codex/config-backup/20260821-163447/
~~~

## 暂未实现

目前没有配置个人分支的私有远程：

- skill-lingchuan 只保存在本机。
- 暂时不能自动同步到第二台电脑。
- 公开 origin 不能作为个人 Skill 备份。
- 跨电脑同步需要后续单独增加私有 remote。

后续增加跨电脑同步时，仍保持“编辑仓库唯一可写、运行仓库只读、Claude 与 Codex 共用”的结构。
