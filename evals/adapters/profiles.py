"""Create self-contained, read-only-by-convention launch templates for a trusted host."""

import hashlib
from pathlib import Path
import shutil
import tempfile

from ..routes import ROOT, routes


def profiles(spec, reminder=None, previous=None):
    key = spec["target"]
    contrast = spec["contrast"]
    names = sorted(routes())
    if key is not None and key not in names:
        raise ValueError("目标必须是分发入口")
    if contrast == "reminder":
        reminder = reminder or (
            "先用测试复现原问题，完成修复后保留可复跑的回归检查。"
            if key == "tdd"
            else None
        )
        if not reminder or not reminder.strip():
            raise ValueError("需要预先确定的等目标简短约定 --reminder")
    elif reminder:
        raise ValueError("仅 reminder 对照需要一句话约定")
    if (contrast == "version") != bool(previous):
        raise ValueError("version 对照需指定旧版的单个技能目录 --previous")
    agreement = [
        line[2:]
        for line in (ROOT / "docs/engineering-mode.md")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.startswith("> ")
    ]
    if len(agreement) != 1:
        raise ValueError("需要唯一的工程约定")
    config = {}
    for arm in (spec["control"], spec["treatment"]):
        members = []
        prefix = ""
        if arm in (
            "bundle",
            "bundle+agreement",
            "with-target",
            "conditional",
            "manual-only",
        ):
            members = names
        elif arm in ("bundle-minus-target", "without-target"):
            members = [n for n in names if n != key]
        elif arm in ("explicit", "skill-material", "previous", "current"):
            members = [key]
            prefix = "$" + key
        elif arm == "one-sentence":
            prefix = reminder
        config[arm] = dict(
            skills=members,
            prefix=prefix,
            append=agreement[0] if contrast == "engineering" else "",
        )
    return config


def digest(root):
    files = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not (p.is_file() or p.is_dir()):
            raise ValueError(f"技能快照含链接或特殊文件 {p}")
        if p.is_file():
            files[p.relative_to(root).as_posix()] = hashlib.sha256(
                p.read_bytes()
            ).hexdigest()
    return files


def export(folder, spec, reminder=None, previous=None):
    config = profiles(spec, reminder, previous)
    destination = folder / "profiles"
    if destination.exists():
        raise FileExistsError(destination)
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        base = Path(temp) / "profiles"
        for arm, entry in config.items():
            target = base / arm / "skills"
            target.mkdir(parents=True)
            for name in entry["skills"]:
                src = previous if arm == "previous" else ROOT / "skills" / name
                if (
                    src.is_symlink()
                    or src.name != name
                    or not (src / "SKILL.md").is_file()
                ):
                    raise ValueError(f"需要名为 {name} 的独立技能包")
                digest(src)
                dest = target / name
                shutil.copytree(src, dest)
                if arm == "manual-only" and name == spec["target"]:
                    policy = dest / "agents/openai.yaml"
                    policy.write_text(
                        policy.read_text(encoding="utf-8").replace(
                            "allow_implicit_invocation: true",
                            "allow_implicit_invocation: false",
                        ),
                        encoding="utf-8",
                    )
                    skill = dest / "SKILL.md"
                    skill.write_text(
                        skill.read_text(encoding="utf-8").replace(
                            "disable-model-invocation: false",
                            "disable-model-invocation: true",
                            1,
                        ),
                        encoding="utf-8",
                    )
        spec["profiles"] = config
        spec["packages"] = digest(base)
        base.rename(destination)
