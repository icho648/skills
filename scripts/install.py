"""Copy whole skill directories without editing any client configuration."""

import argparse
import json
import shutil
import tempfile
from pathlib import Path

from common import (
    ROOT,
    catalog,
    digest,
    lockfile,
    verify_policy,
    verify_review,
    verify_source,
)

MARK = ".skills-managed.json"
OWNER = "icho648/skills@1"


def snapshot(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"拒绝非普通目录 {folder}")
    result = {}
    # iterdir propagates access errors. A partial manifest must never authorize removal.
    pending = [folder]
    while pending:
        directory = pending.pop()
        for p in sorted(directory.iterdir()):
            if p.is_symlink() or not (p.is_file() or p.is_dir()):
                raise ValueError(f"拒绝链接或特殊文件 {p}")
            if p.is_dir():
                pending.append(p)
            if p != folder / MARK:
                result[p.relative_to(folder).as_posix()] = (
                    digest(p) if p.is_file() else None
                )
    return result


def owned(folder):
    current = snapshot(folder)
    mark = folder / MARK
    if not mark.is_file():
        raise ValueError(f"同名目录非本仓库管理 {folder}")
    record = json.loads(mark.read_text(encoding="utf-8"))
    if record != {"owner": OWNER, "name": folder.name, "files": current}:
        raise ValueError(f"检测到本地修改或外部清单 {folder}")
    return current


def apply(target, actions):
    target.mkdir(parents=True, exist_ok=True)
    # Same-volume staging. Keep backups until the entire batch has succeeded.
    work = Path(tempfile.mkdtemp(prefix=".skills-stage-", dir=target))
    changed = []
    try:
        for name, before, after in actions:
            if after is None:
                continue
            staged = work / name
            shutil.copytree(ROOT / "skills" / name, staged, symlinks=True)
            if snapshot(staged) != after or (staged / MARK).exists():
                raise ValueError(f"源目录变动 {name}")
            record = {"owner": OWNER, "name": name, "files": after}
            (staged / MARK).write_text(json.dumps(record, indent=2), encoding="utf-8")
        for name, before, after in actions:
            dest, backup = target / name, work / ("old-" + name)
            if dest.is_symlink() or (owned(dest) if dest.exists() else None) != before:
                raise ValueError(f"安装期间目标已变动 {dest}")
            if before is not None:
                dest.rename(backup)
            changed.append((dest, backup, after))
            if after is not None:
                (work / name).rename(dest)
    except BaseException:
        for dest, backup, after in reversed(changed):
            if dest.is_symlink() or (
                dest.exists() and (after is None or owned(dest) != after)
            ):
                raise ValueError(f"检测到并发修改，原始备份保留于 {work}")
            if dest.exists():
                dest.rename(work / ("failed-" + dest.name))
            if backup.exists():
                backup.rename(dest)
        shutil.rmtree(work)
        raise
    shutil.rmtree(work)


def main(remove=False):
    skills = catalog()
    if remove:
        # Keep v1 packages removable without silently deleting them on upgrade.
        skills.update(
            {
                "to-spec": {"stage": "design"},
                "create-verification-skill": {"stage": "implementation"},
            }
        )
    parser = argparse.ArgumentParser(
        description="安全卸载" if remove else "原样安装独立中文技能包"
    )
    parser.add_argument("--target", type=Path, required=True)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--skill", action="append", choices=skills)
    group.add_argument("--stage", choices=sorted({s["stage"] for s in skills.values()}))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    target = args.target.expanduser().absolute()
    if target.is_symlink():
        raise ValueError("目标路径包含软链接，请使用真实路径")
    target = target.resolve()
    if target.is_relative_to(ROOT) or ROOT.is_relative_to(target):
        raise ValueError("目标不得与本仓库重叠")
    names = list(
        dict.fromkeys(
            args.skill
            or [
                n
                for n, s in skills.items()
                if not args.stage or s["stage"] == args.stage
            ]
        )
    )
    expected = set()
    if not remove:
        lock = lockfile()
        for source in {
            src.split("/", 1)[0] for n in names for src in skills[n]["origins"]
        }:
            verify_source(source, lock[source])
            verify_review(lock[source])
            for item in lock[source]["files"].values():
                expected.update(item["translation"])
    actions = []
    for name in names:
        dest = target / name
        if dest.is_symlink():
            raise ValueError(f"拒绝软链接 {dest}")
        if remove and not args.skill and not (dest / MARK).exists():
            continue
        before = owned(dest) if dest.exists() else None
        after = None if remove else snapshot(ROOT / "skills" / name)
        if after is not None:
            prefix = f"skills/{name}/"
            policy = "agents/openai.yaml"
            files = {p[len(prefix) :] for p in expected if p.startswith(prefix)}
            if files | {policy} != {p for p, h in after.items() if h is not None}:
                raise ValueError(f"源包缺少文件或含未登记内容 {name}")
            verify_policy(name, skills[name], ROOT / "skills" / name)
        if before == after:
            continue
        print(
            "卸载" if remove else "升级" if before else "安装",
            dest,
            "" if remove else skills[name]["trigger"],
        )
        actions.append((name, before, after))
    if not actions:
        print("无变更")
    elif not args.dry_run:
        apply(target, actions)
        print(f"完成 {len(actions)} 项")


def cli(remove=False):
    try:
        main(remove)
    except (ValueError, OSError, KeyError) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    cli()
