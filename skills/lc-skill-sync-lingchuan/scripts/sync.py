#!/usr/bin/env python3
"""将编辑仓库中的个人 Skill 发布到本机运行仓库和统一入口。"""

from __future__ import annotations

import argparse
import ast
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


HOME = Path.home()
EDITOR_REPO = HOME / "project/project-agent/agent-skills"
RUNTIME_REPO = HOME / "project/project-agent/lingchuan-skill"
BRANCH = "skill-lingchuan"
SCOPE_RELATIVE_PATH = Path("config/runtime-skill-scope.conf")
LINK_ROOTS = (HOME / ".claude/skills", HOME / ".agents/skills")
MANIFEST = HOME / ".codex/skills-manifest.md"


class SyncError(RuntimeError):
    pass


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    directory: Path


def run_git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise SyncError(f"git {' '.join(args)} 失败：{detail}")
    return result.stdout.strip()


def require_repo(repo: Path, label: str) -> None:
    if not repo.is_dir() or not (repo / ".git").exists():
        raise SyncError(f"{label}不存在或不是 Git 仓库：{repo}")


def require_clean_branch(repo: Path, label: str) -> None:
    branch = run_git(repo, "branch", "--show-current")
    if branch != BRANCH:
        raise SyncError(f"{label}当前分支为 {branch or 'detached HEAD'}，预期 {BRANCH}")
    status = run_git(repo, "status", "--porcelain")
    if status:
        raise SyncError(f"{label}工作区不干净，先处理以下内容：\n{status}")


def require_local_editor_remote() -> None:
    remote = run_git(RUNTIME_REPO, "remote", "get-url", "editor")
    if Path(remote).expanduser().resolve() != EDITOR_REPO.resolve():
        raise SyncError(f"运行仓库 editor remote 不是编辑仓库：{remote}")


def parse_scope(path: Path) -> tuple[tuple[str, ...], tuple[str, ...]]:
    if not path.is_file():
        raise SyncError(f"缺少运行范围配置：{path}")

    prefixes: list[str] = []
    exact_names: list[str] = []
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if "=" not in line:
            raise SyncError(f"范围配置第 {line_number} 行格式错误：{raw_line}")
        key, value = (part.strip() for part in line.split("=", 1))
        if not value:
            raise SyncError(f"范围配置第 {line_number} 行值为空")
        if key == "prefix":
            prefixes.append(value)
        elif key == "exact":
            exact_names.append(value)
        else:
            raise SyncError(f"范围配置第 {line_number} 行存在未知类型：{key}")

    if not prefixes and not exact_names:
        raise SyncError("运行范围配置没有任何 prefix 或 exact 规则")
    return tuple(dict.fromkeys(prefixes)), tuple(dict.fromkeys(exact_names))


def matches_scope(name: str, prefixes: tuple[str, ...], exact_names: tuple[str, ...]) -> bool:
    return name in exact_names or any(name.startswith(prefix) for prefix in prefixes)


def unquote_yaml_scalar(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        try:
            parsed = ast.literal_eval(value)
        except (SyntaxError, ValueError):
            return value[1:-1]
        if isinstance(parsed, str):
            return parsed
    return value


def read_skill(skill_dir: Path) -> Skill:
    skill_file = skill_dir / "SKILL.md"
    lines = skill_file.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise SyncError(f"Skill 缺少 YAML frontmatter：{skill_file}")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as error:
        raise SyncError(f"Skill frontmatter 未闭合：{skill_file}") from error

    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, value = line.split(":", 1)
        if key in {"name", "description"}:
            fields[key] = unquote_yaml_scalar(value)

    name = fields.get("name", "")
    description = fields.get("description", "")
    if name != skill_dir.name:
        raise SyncError(f"目录名与 Skill name 不一致：{skill_dir.name} != {name or '缺失'}")
    if not description or description in {">", "|", ">-", "|-"}:
        raise SyncError(f"Skill 必须提供单行 description：{skill_file}")
    return Skill(name=name, description=description, directory=skill_dir)


def discover_skills(repo: Path) -> tuple[list[Skill], tuple[str, ...], tuple[str, ...]]:
    prefixes, exact_names = parse_scope(repo / SCOPE_RELATIVE_PATH)
    skills: list[Skill] = []
    skills_root = repo / "skills"
    for skill_dir in sorted(skills_root.iterdir(), key=lambda item: item.name):
        if not skill_dir.is_dir() or not matches_scope(skill_dir.name, prefixes, exact_names):
            continue
        if not (skill_dir / "SKILL.md").is_file():
            continue
        skills.append(read_skill(skill_dir))
    if not skills:
        raise SyncError("运行范围内没有发现任何有效 Skill")
    return skills, prefixes, exact_names


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
    except ValueError:
        return False
    return True


def expected_link_target(link_root: Path, skill: Skill) -> str:
    return os.path.relpath(skill.directory, start=link_root)


def collect_link_issues(skills: list[Skill]) -> list[str]:
    expected = {skill.name: skill for skill in skills}
    issues: list[str] = []
    runtime_skills = (RUNTIME_REPO / "skills").resolve()

    for link_root in LINK_ROOTS:
        if link_root.exists() and not link_root.is_dir():
            issues.append(f"入口不是目录：{link_root}")
            continue
        if link_root.is_dir():
            for entry in link_root.iterdir():
                if entry.name in expected:
                    continue
                if entry.is_symlink() and is_within(entry.resolve(strict=False), runtime_skills):
                    issues.append(f"存在已失效的受管软链接：{entry}")

        for skill in skills:
            link = link_root / skill.name
            if link.is_symlink():
                if link.resolve(strict=False) != skill.directory.resolve():
                    issues.append(f"软链接目标不正确：{link} -> {os.readlink(link)}")
            elif link.exists():
                issues.append(f"受管名称是实体路径，不能替换：{link}")
            else:
                issues.append(f"缺少软链接：{link}")
    return issues


def reconcile_links(skills: list[Skill]) -> tuple[int, int]:
    expected = {skill.name: skill for skill in skills}
    runtime_skills = (RUNTIME_REPO / "skills").resolve()
    stale_links: list[Path] = []

    for link_root in LINK_ROOTS:
        if link_root.exists() and not link_root.is_dir():
            raise SyncError(f"入口不是目录：{link_root}")
        if link_root.is_dir():
            for entry in link_root.iterdir():
                if entry.name in expected:
                    continue
                if entry.is_symlink() and is_within(entry.resolve(strict=False), runtime_skills):
                    stale_links.append(entry)

        for skill in skills:
            link = link_root / skill.name
            if link.is_symlink() and link.resolve(strict=False) != skill.directory.resolve():
                raise SyncError(f"受管名称指向其他位置，不能自动替换：{link} -> {os.readlink(link)}")
            if link.exists() and not link.is_symlink():
                raise SyncError(f"受管名称是实体路径，不能自动替换：{link}")

    for stale_link in stale_links:
        stale_link.unlink()

    changed = 0
    for link_root in LINK_ROOTS:
        link_root.mkdir(parents=True, exist_ok=True)
        for skill in skills:
            link = link_root / skill.name
            target = expected_link_target(link_root, skill)
            if link.is_symlink() and link.resolve(strict=False) == skill.directory.resolve():
                continue
            link.symlink_to(target)
            changed += 1
    return changed, len(stale_links)


def markdown_escape(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ").strip()


def render_manifest(skills: list[Skill]) -> str:
    lines = [
        "# 凌川自有 Skill 清单",
        "",
        "> 本文件由 `lc-skill-sync-lingchuan` 根据运行范围配置和各 Skill 的 frontmatter 自动生成，请勿手动编辑。",
        ">",
        "> 运行入口统一为 `~/.agents/skills/<name>/SKILL.md`；Skill 只能在 `~/project/project-agent/agent-skills` 的 `skill-lingchuan` 分支修改。",
        "",
        "| Skill | 触发关键词与适用场景 | Skill 路径 |",
        "|---|---|---|",
    ]
    for skill in skills:
        lines.append(
            f"| {skill.name} | {markdown_escape(skill.description)} | "
            f"~/.agents/skills/{skill.name}/SKILL.md |"
        )
    lines.extend(
        [
            "",
            "## 维护规则",
            "",
            "- 新增、删除或改名 Skill 后，执行 `lc-skill-sync-lingchuan` 自动更新本文件。",
            "- 每个受管目录必须具有根级 `SKILL.md`，且目录名与 frontmatter `name` 一致。",
            "- 工具 Skill、Codex 系统 Skill、插件 Skill 和不匹配运行范围的仓库 Skill 不写入本文件。",
            "- 不在运行入口或运行仓库中修改 Skill。",
            "",
        ]
    )
    return "\n".join(lines)


def write_manifest(content: str) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=MANIFEST.parent, delete=False
    ) as temp_file:
        temp_file.write(content)
        temp_path = Path(temp_file.name)
    temp_path.chmod(0o644)
    temp_path.replace(MANIFEST)


def preflight() -> None:
    require_repo(EDITOR_REPO, "编辑仓库")
    require_repo(RUNTIME_REPO, "运行仓库")
    require_clean_branch(EDITOR_REPO, "编辑仓库")
    require_clean_branch(RUNTIME_REPO, "运行仓库")
    require_local_editor_remote()


def check() -> None:
    preflight()
    editor_head = run_git(EDITOR_REPO, "rev-parse", "HEAD")
    runtime_head = run_git(RUNTIME_REPO, "rev-parse", "HEAD")
    if editor_head != runtime_head:
        raise SyncError(
            f"运行仓库未同步：editor={editor_head[:7]}，runtime={runtime_head[:7]}"
        )

    skills, _, _ = discover_skills(RUNTIME_REPO)
    issues = collect_link_issues(skills)
    expected_manifest = render_manifest(skills)
    if not MANIFEST.is_file() or MANIFEST.read_text(encoding="utf-8") != expected_manifest:
        issues.append(f"Codex Skill 清单需要更新：{MANIFEST}")
    if issues:
        raise SyncError("本机运行环境不一致：\n- " + "\n- ".join(issues))

    print(f"✅ 本机运行环境一致：{len(skills)} 个 Skill，提交 {editor_head[:7]}")


def sync() -> None:
    preflight()
    before = run_git(RUNTIME_REPO, "rev-parse", "HEAD")
    run_git(RUNTIME_REPO, "fetch", "editor", BRANCH)
    run_git(RUNTIME_REPO, "merge", "--ff-only", f"editor/{BRANCH}")
    after = run_git(RUNTIME_REPO, "rev-parse", "HEAD")
    editor_head = run_git(EDITOR_REPO, "rev-parse", "HEAD")
    if after != editor_head:
        raise SyncError(f"fast-forward 后提交仍不一致：editor={editor_head[:7]}，runtime={after[:7]}")

    skills, _, _ = discover_skills(RUNTIME_REPO)
    changed_links, removed_links = reconcile_links(skills)
    write_manifest(render_manifest(skills))
    check()

    if before == after:
        commit_result = f"提交未变化（{after[:7]}）"
    else:
        commit_result = f"提交 {before[:7]} → {after[:7]}"
    print(
        f"✅ 同步完成：{commit_result}；"
        f"更新软链接 {changed_links} 个，清理旧软链接 {removed_links} 个"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="只检查，不修改")
    mode.add_argument("--sync", action="store_true", help="执行本机同步")
    args = parser.parse_args()

    try:
        if args.check:
            check()
        else:
            sync()
    except SyncError as error:
        print(f"❌ {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
