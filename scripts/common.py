"""Shared, offline repository invariants."""

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGES = {
    "design": "需求设计",
    "implementation": "计划实施",
    "review": "复盘审核",
    "shared": "跨阶段通用",
}
SOURCES = {"mattpocock": "mattpocock/skills", "poteto": "cursor/plugins"}


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe(path):
    if not re.fullmatch(r"[A-Za-z0-9_./-]+", path) or any(
        part in {"", ".", ".."} for part in path.split("/")
    ):
        raise ValueError(f"非法路径 {path}")
    return path


def catalog():
    entries = read("catalog/skills.json")
    if any(not re.fullmatch("[a-z][a-z0-9-]*", n) for n in entries):
        raise ValueError("非法技能名称")
    return entries


def reject_links(folder):
    if folder.is_symlink() or any(p.is_symlink() for p in folder.rglob("*")):
        raise ValueError(f"拒绝链接 {folder}")


def lockfile():
    reject_links(ROOT / "upstream")
    lock = read("upstream/sources.lock.json")
    if set(lock) != set(SOURCES):
        raise ValueError("来源清单异常")
    for key, src in lock.items():
        if src["repo"] != SOURCES[key] or not re.fullmatch(
            "[a-f0-9]{40}", src["commit"]
        ):
            raise ValueError(f"非许可来源或无效版本 {key}")
        for path, entry in src["files"].items():
            prefix = "pstack/" if key == "poteto" else ""
            if safe(path) != prefix + "LICENSE" and not path.startswith(
                prefix + "skills/"
            ):
                raise ValueError(path)
            for local in entry["translation"]:
                if not safe(local).startswith("skills/"):
                    raise ValueError(local)
    return lock


def verify_source(key, src):
    for path, f in src["files"].items():
        original = ROOT / "upstream" / key / (path + ".orig")
        if original.is_symlink() or digest(original) != f["sha256"]:
            raise ValueError(f"原件校验失败 {path}")


def verify_review(src):
    reject_links(ROOT / "skills")
    for path, f in src["files"].items():
        expected = "checked" if f["translation"] else "original-only"
        if f["status"] != expected or f["basis"] != src["commit"]:
            raise ValueError(f"待复核 {path}")
        hashes = {p: digest(ROOT / p) for p in f["translation"]}
        if hashes != f["local_sha256"]:
            raise ValueError(f"译文变动未复核 {path}")


# An allowlist protects manual skills even if both package metadata files drift.
CONDITIONAL = frozenset(
    "domain-modeling teach tdd verify verification-kit code-review blast-radius retro correct".split()
)


def verify_policy(name, item, folder):
    enabled = name in CONDITIONAL
    yaml = (folder / "agents/openai.yaml").read_text(encoding="utf-8")
    text = (folder / "SKILL.md").read_text(encoding="utf-8")
    header = text.split("---\n", 2)
    if (
        yaml.strip() != "policy:\n  allow_implicit_invocation: " + str(enabled).lower()
        or len(header) != 3
        or header[0]
        or header[1]
        .splitlines()
        .count("disable-model-invocation: " + str(not enabled).lower())
        != 1
        or header[1].splitlines().count("name: " + name) != 1
        or (
            not item["trigger"].startswith("条件式自动 · ")
            if enabled
            else item["trigger"] != "仅手动"
        )
    ):
        raise ValueError(f"调用策略异常 {name}")
