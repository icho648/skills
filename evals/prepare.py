"""Check upstream metadata, then cache pinned public benchmark files outside this repo."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import urllib.request
import sys
import secrets

import yaml
from concurrent.futures import ThreadPoolExecutor

if __package__:
    from .routes import GUIDE, routes
    from .sample import draw
else:
    from routes import GUIDE, routes
    from sample import draw

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "evals/baseline.yaml"
SOURCES = ROOT / "evals/sources.yaml"


def load_sources():
    registry = yaml.safe_load(SOURCES.read_text(encoding="utf-8"))
    baseline = yaml.safe_load(LOCK.read_text(encoding="utf-8"))
    if registry.keys() != baseline.keys():
        raise ValueError("来源与基准不一致")
    sources = {key: entry | baseline[key] for key, entry in registry.items()}
    for key, s in sources.items():
        if not re.fullmatch(r"[a-z0-9-]+", key):
            raise ValueError(key)
        if s["host"] not in {"github", "huggingface"} or not re.fullmatch(
            r"[a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+", s["repo"]
        ):
            raise ValueError(key)
        if not re.fullmatch("[0-9a-f]{40}", s["revision"]):
            raise ValueError(key)
        fixed = s["fixed"]
        if (
            not s["files"]
            or set(fixed) != set(s.get("projects", [key]))
            or not all(isinstance(v, str) and v.strip() for v in fixed.values())
            or len(set(fixed.values())) != len(fixed)
        ):
            raise ValueError(key)
        for path, digest in s["files"].items():
            if not re.fullmatch(
                r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*(/[a-zA-Z0-9_-][a-zA-Z0-9_.-]*)*", path
            ):
                raise ValueError(path)
            if not re.fullmatch("[0-9a-f]{64}", digest):
                raise ValueError(path)
    return sources


def remote(s):
    repo = s["repo"]
    if s["host"] == "github":
        url = f"https://api.github.com/repos/{repo}/commits/main"
    else:
        url = f"https://huggingface.co/api/datasets/{repo}"
    with urllib.request.urlopen(url, timeout=25) as response:
        revision = json.load(response)["sha"]
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError(repo)
    return revision


def url_for(s, path):
    repo, revision = s["repo"], s["revision"]
    if s["host"] == "github":
        return f"https://raw.githubusercontent.com/{repo}/{revision}/{path}"
    return f"https://huggingface.co/datasets/{repo}/resolve/{revision}/{path}"


def digest(stream, output=None):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(block)
        if output is not None:
            output.write(block)
    return h.hexdigest()


def prepare(cache, key, s, offline=False):
    for rel, expected in s["files"].items():
        path = cache / key / s["revision"] / rel
        if path.resolve() != path or path.is_relative_to(ROOT):
            raise ValueError(f"缓存路径不安全 {path}")
        if path.exists():
            with path.open("rb") as f:
                if digest(f) != expected:
                    raise ValueError(f"缓存校验失败 {path}")
            continue
        if offline:
            raise FileNotFoundError(f"离线缓存缺失 {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            part = Path(tmp) / "download"
            with (
                urllib.request.urlopen(url_for(s, rel), timeout=120) as response,
                part.open("wb") as out,
            ):
                if digest(response, out) != expected:
                    raise ValueError(f"下载校验失败 {path}")
            os.replace(part, path)


def fingerprints():
    files = [
        LOCK,
        SOURCES,
        *LOCK.parent.glob("*.py"),
        *LOCK.parent.glob("*.md"),
        *LOCK.parent.glob("adapters/*.py"),
        *LOCK.parent.glob("adapters/*.yaml"),
        LOCK.parent / "adapters/README.md",
        *GUIDE.glob("*.md"),
        GUIDE.parent / "SKILL.md",
        ROOT / "AGENTS.md",
        ROOT / "catalog/skills.json",
        ROOT / "docs/engineering-mode.md",
        *(p for p in (ROOT / "skills").rglob("*") if p.is_file()),
        GUIDE.parent / "agents/openai.yaml",
    ]
    return {
        str(p.relative_to(ROOT).as_posix()): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(files)
    }


def main():
    sources = load_sources()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=sorted(sources), action="append")
    parser.add_argument(
        "--cache", type=Path, default=Path.home() / ".cache/skills-evals"
    )
    routing = routes()
    parser.add_argument(
        "--skill", choices=sorted(routing), help="仅选择该技能可用的外部材料"
    )
    parser.add_argument(
        "--method", choices=list("ABCD"), help="单项 A、整套 B、协作 C、复用 D"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="仅比较上游版本")
    mode.add_argument("--offline", action="store_true", help="只校验已缓存的锁定版本")
    parser.add_argument(
        "--draw", action="store_true", help="仅输出分组清单，不执行模型"
    )
    parser.add_argument("--seed", help="复现一轮抽样，默认每轮新种子")
    parser.add_argument(
        "--exclude", action="append", default=[], help="排除已用于调优的动态任务 ID"
    )
    args = parser.parse_args()
    if (args.check and args.draw) or (
        (args.seed is not None or args.exclude) and not args.draw
    ):
        parser.error("--draw 可配合 --seed、--exclude，不能与 --check 同用")
    cache = args.cache.expanduser().resolve()
    if cache.is_relative_to(ROOT):
        parser.error("缓存必须放在仓库外")
    route = routing.get(args.skill)
    allowed = route["sources"] if route else list(sources)
    if not allowed:
        parser.error(f"{args.skill} 不适合自动抽题。{route['evidence']}")
    if args.source and not set(args.source) <= set(allowed):
        parser.error("指定来源与维护选题不符")
    keys = list(dict.fromkeys(args.source or allowed))

    def check(key):
        s = sources[key]
        try:
            status = "离线"
            if not args.offline:
                head = remote(s)
                status = (
                    "最新"
                    if head == s["revision"]
                    else f"发现更新 {head}，本轮仍用锁定版本"
                )
            if key == "together" and not args.offline:
                aux = yaml.safe_load(
                    (LOCK.parent / "adapters/materials.yaml").read_text(
                        encoding="utf-8"
                    )
                )[key]
                head = remote({"host": "github", "repo": aux["repo"]})
                status += (
                    " · 模拟器版本一致"
                    if head == aux["revision"]
                    else f" · 模拟器有更新 {head}，本轮不换版"
                )
            if not args.check:
                prepare(cache, key, s, args.offline)
                status += f" · {len(s['files'])} 份文件校验通过"
            return True, f"{key} · {s['revision']} · {status}"
        except (OSError, ValueError, KeyError) as exc:
            return False, f"{key} · 检查失败 · {exc}"

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(check, keys))
    for _, line in results:
        print(line, file=sys.stderr)
    if not all(ok for ok, _ in results):
        return 1
    if args.draw:
        seed = secrets.token_hex(16) if args.seed is None else args.seed
        try:
            plan = draw({k: sources[k] for k in keys}, cache, seed, args.exclude)
        except (OSError, ValueError, KeyError) as exc:
            parser.error(str(exc))
        plan.update(
            exclude=sorted(set(args.exclude)),
            protocol="v2",
            skill=args.skill,
            method=args.method or (route["method"] if route else "B"),
            inputs=fingerprints(),
        )
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
