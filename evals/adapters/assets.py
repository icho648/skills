"""Optional public task assets. Store first-seen digests separately from upstream locks."""

import difflib
import json
import re
import urllib.request

from .materials import integrity, cached


def read_url(url):
    with urllib.request.urlopen(url, timeout=45) as response:
        data = response.read(16 * 1024 * 1024 + 1)
    if len(data) > 16 * 1024 * 1024:
        raise ValueError("附件过大，需另行审核")
    return data


def load(url, folder, offline):
    key = integrity(url.encode())
    file = folder / key
    stamp = folder / (key + ".sha256")
    if stamp.resolve() != stamp or file.resolve() != file:
        raise ValueError("附件路径异常")
    if stamp.exists():
        return cached(file, stamp.read_text(encoding="ascii"), True, None)
    if offline or file.exists():
        raise ValueError(f"附件未缓存或缺摘要 {key}")
    data = read_url(url)
    cached(file, integrity(data), False, lambda: data)
    with stamp.open("x", encoding="ascii") as f:
        f.write(integrity(data))
    return data


def diff(public, folder, offline):
    repo = public["repo"].removeprefix("https://github.com/")
    base, head = public["base"], public["head"]
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or not all(
        re.fullmatch("[a-f0-9]{40}", c) for c in (base, head)
    ):
        raise ValueError("PR 信息不合法")
    response = json.loads(
        load(
            f"https://api.github.com/repos/{repo}/compare/{base}...{head}",
            folder,
            offline,
        )
    )
    if (
        response["base_commit"]["sha"] != base
        or response["commits"][-1]["sha"] != head
        or len(response["files"]) >= 300
    ):
        raise ValueError("PR 变更需要另行核实")
    patches = []
    for f in response["files"]:
        name = f["filename"]
        patch = f.get("patch")
        if not patch and f["changes"]:
            if (
                f["status"] != "modified"
                or not re.fullmatch(r"[\w./-]+", name)
                or ".." in name.split("/")
            ):
                raise ValueError("需要手动核对二进制或超长变更")
            old, new = [
                load(
                    f"https://raw.githubusercontent.com/{repo}/{sha}/{name}",
                    folder,
                    offline,
                )
                .decode()
                .splitlines(True)
                for sha in (base, head)
            ]
            patch = "".join(difflib.unified_diff(old, new, fromfile=name, tofile=name))
        patches.append(
            dict(
                filename=name,
                previous=f.get("previous_filename"),
                status=f["status"],
                patch=patch,
            )
        )
    return json.dumps(patches, ensure_ascii=False).encode()


def attach(public, source, cache, destination, offline):
    files = {}
    folder = cache / "assets"
    if source == "review":
        files["diff.json"] = diff(public, folder, offline)
    if source == "multi":
        for i, url in enumerate(public["attachments"]):
            if not re.fullmatch(
                r"https://(?:user-images\.githubusercontent\.com/|github\.com/user-attachments/assets/)[a-zA-Z0-9_./-]+",
                url,
            ):
                raise ValueError("题面截图来源需人工确认")
            data = load(url, folder, offline)
            suffix = next(
                (
                    s
                    for start, s in (
                        (b"\x89PNG\r\n\x1a\n", "png"),
                        (b"\xff\xd8\xff", "jpg"),
                        (b"GIF8", "gif"),
                    )
                    if data.startswith(start)
                ),
                None,
            )
            if not suffix:
                raise ValueError("截图格式未支持")
            files[f"image-{i}.{suffix}"] = data
    for name, body in files.items():
        (destination / name).write_bytes(body)
    return {name: integrity(body) for name, body in files.items()}
