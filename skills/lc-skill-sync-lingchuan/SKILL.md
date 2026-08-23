---
name: lc-skill-sync-lingchuan
description: 将凌川个人 Skill 从编辑仓库安全发布到本机只读运行仓库，并按统一范围配置维护 Claude、Codex 软链接。当用户说“同步凌川skill”“同步本机skill”“发布个人skill”“更新运行仓库”或“重建skill软链接”时使用；向蔚然公司仓库贡献时改用 lc-skill-sync-weiran。
---

# 同步凌川本机 Skill

把编辑仓库 `~/project/project-agent/agent-skills` 中已经提交的 `feature/lc-skill-local` 分支，fast-forward 到运行仓库 `~/project/project-agent/lingchuan-skill`，再维护 Claude 与 Codex 的统一运行入口。

## 唯一配置源

运行 Skill 的选择规则位于编辑仓库根目录：

```text
config/runtime-skill-scope.conf
```

脚本必须读取该文件。不要在 `SKILL.md` 或脚本中重复硬编码 `lc-`、`fe-`、`devops-workflow`，也不要维护逐个 Skill 白名单。

当前规则的含义：

- `prefix=<前缀>`：纳管匹配该前缀且具有根级 `SKILL.md` 的目录。
- `exact=<名称>`：纳管名称完全匹配且具有根级 `SKILL.md` 的目录。

## 执行方式

只检查，不修改：

```bash
python3 ~/project/project-agent/agent-skills/skills/lc-skill-sync-lingchuan/scripts/sync.py --check
```

执行本机同步：

```bash
python3 ~/project/project-agent/agent-skills/skills/lc-skill-sync-lingchuan/scripts/sync.py --sync
```

用户明确要求同步、发布或更新本机运行 Skill 时，直接执行 `--sync`。用户只问状态、是否一致或是否需要同步时，执行 `--check`。

## 同步结果

`--sync` 必须完成以下工作：

1. 确认编辑仓库和运行仓库都在 `feature/lc-skill-local` 分支且工作区干净。
2. 运行仓库从本地 `editor/feature/lc-skill-local` 执行 `fetch` 和 `merge --ff-only`。
3. 从运行仓库重新读取 `config/runtime-skill-scope.conf`，发现所有应运行的 Skill。
4. 对 `~/.claude/skills` 和 `~/.agents/skills` 建立并校验指向运行仓库的相对软链接。
5. 只清理指向运行仓库、但已经不再匹配配置的旧受管软链接；不得删除实体目录或外部软链接。
6. 完成后重新检查仓库提交和软链接一致性。Codex 直接从 `~/.agents/skills` 读取各 Skill 的 `name` 与 `description`，不维护额外清单。

## 停止条件

遇到以下任一情况立即停止并报告，不要自动修复：

- 编辑仓库存在未提交内容。先由用户确认并提交，未提交内容不会发布。
- 运行仓库存在未提交内容，或不是 `feature/lc-skill-local` 分支。
- 运行仓库无法 fast-forward，需要回编辑仓库处理历史。
- 受管名称对应实体文件、实体目录或指向其他位置的软链接。
- Skill 目录名与其 frontmatter `name` 不一致，或缺少单行 `description`。

## 边界

- 不修改编辑仓库中的 Skill 内容。
- 不在运行仓库 commit、push、rebase 或解决冲突。
- 不访问网络远程，不推送 `origin` 或 `upstream`。
- 不调用 `lc-skill-sync-weiran`；公司贡献与本机发布是两个独立流程。
- 新增、删除或改名 Skill 后，同步完成应建议用户重启 Claude Code 与 Codex 以刷新发现缓存。
