"""Validate distributable packages and their provenance without network access."""

import re
from pathlib import Path
from collections import Counter

import yaml
from markdown_it import MarkdownIt

from common import ROOT, STAGES, catalog, lockfile, read, verify_review, verify_source

CORE = set(
    "in-your-own-words grilling reframe sharpen to-spec to-tickets create-verification-skill tdd handoff bro correct retro no-prose improve-codebase-architecture".split()
)


def require(ok, message):
    if not ok:
        raise ValueError(str(message))


def links(path, base):
    for token in MarkdownIt("commonmark").parse(path.read_text(encoding="utf-8")):
        for child in token.children or []:
            if child.type != "link_open":
                continue
            url = child.attrGet("href")
            if url.startswith(("https://", "http://", "#")):
                continue
            target = (path.parent / url.split("#")[0]).resolve()
            require(target.is_relative_to(base) and target.exists(), f"{path} → {url}")


def validate():
    lock = lockfile()
    reviews = read("catalog/selection.json")
    entries = catalog()
    require(set(entries) == CORE, "核心清单偏差")
    require(
        sum(len(v["inventory"]) for v in lock.values()) == len(entries) + len(reviews),
        "上游清单不完整",
    )
    require(
        Counter(s["stage"] for s in entries.values())
        == {"design": 6, "implementation": 4, "review": 4},
        "阶段偏差",
    )
    for key, item in [*entries.items(), *reviews.items()]:
        for field in ("tradeoff", "advice"):
            require(item.get(field, "").strip(), f"{key} 缺少取舍说明 {field}")
    for name, item in entries.items():
        for field in ("title", "summary", "example", "response", "demoRef", "credit"):
            require(item.get(field, "").strip(), f"{name} 缺少展示内容 {field}")
    for path, record in reviews.items():
        require(record.get("stage") in STAGES, f"{path} 缺少有效的选型阶段")
        require(
            record.get("grade") in {"优先", "候选", "参考", "别名", "原则", "暂缓"}
            and record.get("reason", "").strip(),
            f"{path} 缺少选型结论或说明",
        )
    packages = ROOT / "skills"
    require(
        {
            p.relative_to(ROOT).as_posix()
            for p in ROOT.rglob("SKILL.md")
            if ".venv" not in p.parts
        }
        == {"skills/" + n + "/SKILL.md" for n in entries},
        "入口缺失或重复",
    )
    expected = set()
    decisions = set()
    originals = set()
    for key, src in lock.items():
        verify_source(key, src)
        verify_review(src)
        for path in src["inventory"]:
            name = Path(path).parent.name
            if entries.get(name, {}).get("source") != key:
                decisions.add(path)
            else:
                require(
                    src["files"][path]["translation"][0] == f"skills/{name}/SKILL.md",
                    path,
                )
        for path, entry in src["files"].items():
            original = ROOT / "upstream" / key / (path + ".orig")
            originals.add(original)
            targets = entry["translation"]
            if path.endswith("LICENSE"):
                require(
                    original.read_text(encoding="utf-8").startswith("MIT License"), path
                )
                require(
                    all(
                        original.read_bytes() == (ROOT / p).read_bytes()
                        for p in targets
                    ),
                    path,
                )
            elif not path.endswith(".yaml"):
                require(targets, f"缺少译文 {path}")
                for local in targets:
                    content = (ROOT / local).read_text(encoding="utf-8")
                    require(
                        re.search("[一-鿿]", content)
                        and len(content.encode())
                        > original.stat().st_size
                        * (0.10 if "section" in entry else 0.32),
                        local,
                    )
                    require(
                        "待翻译" not in content and "undefined" not in content, local
                    )
                    if len(targets) > 1 and entry["skill"] != "grilling":
                        require(
                            content == (ROOT / targets[0]).read_text(encoding="utf-8"),
                            local,
                        )
                if entry["skill"] == "grilling":
                    require(
                        (ROOT / targets[0])
                        .read_text(encoding="utf-8")
                        .split("---\n", 2)[2]
                        in (ROOT / targets[1]).read_text(encoding="utf-8"),
                        "访谈副本漂移",
                    )
            expected.update(targets)
    require(originals == set((ROOT / "upstream").rglob("*.orig")), "原件清单不一致")
    require(decisions == set(reviews), "选型记录缺失或过期")
    for n in entries:
        base = packages / n
        text = (base / "SKILL.md").read_text(encoding="utf-8")
        start, front, body = text.split("---\n", 2)
        meta = yaml.safe_load(front)
        require(
            not start
            and meta["name"] == n
            and meta["disable-model-invocation"] is True,
            n,
        )
        require(
            re.search("[一-鿿]", meta["description"]) and re.search("[一-鿿]", body), n
        )
        policy = base / "agents/openai.yaml"
        require(
            yaml.safe_load(policy.read_text(encoding="utf-8"))["policy"][
                "allow_implicit_invocation"
            ]
            is False,
            n,
        )
        expected.add(policy.relative_to(ROOT).as_posix())
        for doc in base.rglob("*.md"):
            links(doc, base)
    require(
        expected
        == {p.relative_to(ROOT).as_posix() for p in packages.rglob("*") if p.is_file()},
        "包清单不符",
    )
    for doc in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]:
        if doc.exists():
            links(doc, ROOT)
    print(
        f"通过 · {len(entries)} 个手动入口 · {len(originals)} 份英文原件 · {len(decisions)} 项额外评估"
    )


if __name__ == "__main__":
    validate()
