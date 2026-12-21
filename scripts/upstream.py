"""One-way public Git reads. No checkout, hooks, push, credentials or user remotes."""

import argparse
import hashlib
import json
import os
import shutil
import uuid
import subprocess
import tempfile
from pathlib import Path

from common import ROOT, SOURCES, lockfile, verify_source


def git(directory, *args, data=False):
    env = {
        k: os.environ[k]
        for k in (
            "PATH",
            "SYSTEMROOT",
            "TMPDIR",
            "TEMP",
            "TMP",
            "HTTPS_PROXY",
            "NO_PROXY",
            "https_proxy",
            "no_proxy",
            "SSL_CERT_FILE",
        )
        if k in os.environ
    }
    env.update(
        HOME=str(directory),
        USERPROFILE=str(directory),
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_TERMINAL_PROMPT="0",
        GIT_ALLOW_PROTOCOL="https",
        GIT_NO_REPLACE_OBJECTS="1",
    )
    raw = subprocess.check_output(
        [
            "git",
            "-c",
            "http.followRedirects=false",
            "-c",
            "credential.helper=",
            "-c",
            "core.hooksPath=" + os.devnull,
            "--no-pager",
            *args,
        ],
        cwd=directory,
        env=env,
        timeout=120,
    )
    return raw if data else raw.decode("utf-8").strip()


def scope(key):
    return (
        ["pstack/skills", "pstack/automations", "pstack/LICENSE"]
        if key == "poteto"
        else ["skills", "LICENSE"]
    )


def inspect(folder, key, src):
    url = "https://github.com/" + SOURCES[key] + ".git"
    old = src["commit"]
    git(folder, "init", "--bare", "-q")
    git(folder, "fetch", "-q", "--depth=1", "--no-tags", url, "refs/heads/main")
    new = git(folder, "rev-parse", "FETCH_HEAD")
    print(key, old, "→", new)
    if new == old:
        print("版本一致")
        return None
    git(folder, "fetch", "-q", "--depth=1", "--no-tags", url, old)
    paths = scope(key)
    print(git(folder, "diff", "-M", "--name-status", old, new, "--", *paths))
    print("行为、依赖及模板逐行差异（需人工判读）")
    print(
        git(
            folder,
            "diff",
            "--no-ext-diff",
            "--no-textconv",
            "-M",
            old,
            new,
            "--",
            *paths,
        )
    )
    return new


def update(folder, key, lock, new):
    src = lock[key]
    current = ROOT / "upstream"
    old = src["commit"]
    # Review directory membership and changes of type before accepting new bytes.
    tracked = set(src["files"])
    folders = {
        p.split("/SKILL.md")[0] + "/"
        for p in tracked
        if p.endswith("/SKILL.md") and "section" not in src["files"][p]
    }
    index = {}
    for record in git(
        folder, "ls-tree", "-rz", new, "--", *scope(key), data=True
    ).split(b"\0"):
        if record:
            meta, path = record.decode().split("\t", 1)
            index[path] = meta.split()[0]
    additions = [
        p for p in index if p not in tracked and any(p.startswith(d) for d in folders)
    ]
    if additions:
        raise ValueError(f"新增资源，先人工确认依赖并更新映射 {additions}")
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".upstream-") as t:
        staged, backup = (
            Path(t) / "new",
            ROOT / (".upstream-backup-" + uuid.uuid4().hex),
        )
        shutil.copytree(current, staged, symlinks=True)
        if any(p.is_symlink() for p in staged.rglob("*")):
            raise ValueError("快照包含链接")
        for p, entry in src["files"].items():
            if index.get(p) not in {"100644", "100755"}:
                raise ValueError(f"删除、改名或非普通文件，需人工处理 {p}")
            content = git(folder, "cat-file", "blob", f"{new}:{p}", data=True)
            h = hashlib.sha256(content).hexdigest()
            if h != entry["sha256"]:
                if p.endswith("LICENSE"):
                    raise ValueError("许可变更，需人工复核")
                (staged / key / (p + ".orig")).write_bytes(content)
                entry.update(sha256=h, status="needs-review")
                print("待复核", p, *entry["translation"])
            elif entry["basis"] == old and entry["status"] != "needs-review":
                entry["basis"] = new
        inventory = sorted(p for p in index if p.endswith("/SKILL.md"))
        if inventory != sorted(src["inventory"]):
            print("入口清单已变化，需更新选型记录")
        src.update(commit=new, inventory=inventory)
        (staged / "sources.lock.json").write_text(
            json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        current.rename(backup)
        try:
            staged.rename(current)
        except BaseException:
            backup.rename(current)
            raise
        shutil.rmtree(backup)


def cli(writable=False):
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=SOURCES, required=writable)
    if writable:
        parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    lock = lockfile()
    failed = False
    for key in [args.source] if args.source else SOURCES:
        try:
            src = lock[key]
            verify_source(key, src)
            with tempfile.TemporaryDirectory() as d:
                new = inspect(Path(d), key, src)
                if new and writable and args.apply:
                    update(Path(d), key, lock, new)
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            failed = True
            print(key, "检查或更新失败", exc)
    if failed:
        raise SystemExit(1)
