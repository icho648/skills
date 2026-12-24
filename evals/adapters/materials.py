"""Fetch only pinned upstream data. Never run an upstream command."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import tempfile
import urllib.parse
import urllib.request

import yaml

from ..prepare import ROOT, prepare

LOCK = Path(__file__).with_name("materials.yaml")


def integrity(data, git=False):
    if git:
        # Git blob object ID from a separately SHA-256-pinned manifest.
        return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    return hashlib.sha256(data).hexdigest()


def cached(path, expected, offline, download, git=False):
    if path.resolve() != path or path.is_relative_to(ROOT):
        raise ValueError(f"不安全路径 {path}")
    if path.is_file():
        data = path.read_bytes()
    else:
        if offline:
            raise FileNotFoundError(f"离线缺少 {path.name}")
        data = download()
    if integrity(data, git) != expected:
        raise ValueError(f"材料校验失败 {path.name}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            part = Path(tmp) / "file"
            part.write_bytes(data)
            part.replace(path)
    return data


def acquire(cache, key, source, ids, offline):
    if key in ("multi", "poly"):
        return {}
    spec = yaml.safe_load(LOCK.read_text(encoding="utf-8"))[key]
    repo, rev = spec["repo"], spec["revision"]
    if (
        not re.fullmatch(r"[\w.-]+/[\w.-]+", repo)
        or not re.fullmatch("[a-f0-9]{40}", rev)
        or (key != "together" and (rev, repo) != (source["revision"], source["repo"]))
    ):
        raise ValueError(f"附加来源需与主清单同步复核 {key}")
    root = cache / "materials" / key / rev
    if key == "handoff":
        if any(
            not re.fullmatch(r"data/(runs|handoffs)/data-[0-9]+\.parquet", p)
            for p in spec["files"]
        ):
            raise ValueError("交接索引路径异常")
        prepare(cache / "materials", key, spec | {"host": "huggingface"}, offline)
        return {p: root / p for p in spec["files"]}

    def tree():
        with urllib.request.urlopen(
            f"https://api.github.com/repos/{repo}/git/trees/{rev}?recursive=1",
            timeout=40,
        ) as stream:
            d = json.load(stream)
        if d["sha"] != rev or d["truncated"]:
            raise ValueError("上游清单不完整")
        entries = {
            n["path"]: n["sha"]
            for n in d["tree"]
            if n["type"] == "blob"
            and n["mode"] in ("100644", "100755")
            and n["path"].startswith(("tasks/", "golden/"))
        }
        return json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()

    files = json.loads(cached(root / "tree.json", spec["tree"], offline, tree))
    prefixes = tuple(
        "golden/" + i.replace("/", "_").replace("#", "_") + "-"
        if key == "review"
        else f"tasks/{i}/"
        for i in ids
    )

    def get(rel):
        if any(x in ("", ".", "..") or "\\" in x or ":" in x for x in rel.split("/")):
            raise ValueError(rel)

        def fetch():
            url = (
                f"https://raw.githubusercontent.com/{repo}/{rev}/"
                + urllib.parse.quote(rel)
            )
            with urllib.request.urlopen(url, timeout=50) as stream:
                return stream.read()

        cached(root / rel, files[rel], offline, fetch, True)
        return rel, root / rel

    with ThreadPoolExecutor(max_workers=5) as pool:
        return dict(pool.map(get, [p for p in files if p.startswith(prefixes)]))
