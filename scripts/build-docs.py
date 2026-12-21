"""Compile the field guide into one offline HTML document."""

import json
from pathlib import Path

from markdown_it import MarkdownIt
from common import ROOT, catalog, lockfile, read, verify_review, verify_source

MD = MarkdownIt("commonmark", {"html": False}).enable("table")
TEMPLATES = Path(__file__).parent / "site"


def content(path):
    return (ROOT / path).read_text(encoding="utf-8")


def page(text):
    return MD.render(text)


def main():
    sources, entries = lockfile(), catalog()
    decisions = read("catalog/selection.json")
    rows = []
    for key, src in sources.items():
        verify_source(key, src)
        verify_review(src)
        prefix = "https://github.com/" + src["repo"] + "/blob/" + src["commit"] + "/"
        author = "Matt Pocock" if key == "mattpocock" else "Lauren Tan · Poteto"
        for path in src["inventory"]:
            name = path.split("/")[-2]
            default = (
                "核心 " + entries[name]["summary"]
                if name in entries and entries[name]["source"] == key
                else ""
            )
            grade, reason = (default or decisions[path]).split(" ", 1)
            rows.append((grade, name, author, reason, prefix + path, key))
        for path, f in src["files"].items():
            if path.endswith("LICENSE"):
                continue
            for dest in f["translation"]:
                _, name, rel = dest.split("/", 2)
                item = entries[name]
                item.update(author=author, commit=src["commit"])
                pair = {"url": prefix + path, "path": path}
                for lang, file in [("zh", dest), ("en", f"upstream/{key}/{path}.orig")]:
                    raw = content(file)
                    body = raw.split("---\n", 2)[-1] if raw.startswith("---\n") else raw
                    if lang == "en" and "section" in f:
                        if f["skill"] == "arena":
                            body = body[
                                body.index("## Phase B:") : body.index("## Phase D:")
                            ]
                        elif f["skill"] == "poteto-mode":
                            body = body[
                                body.index("## Subagents") : body.index(
                                    "## Writing the reply"
                                )
                            ]
                    pair[lang] = {"raw": raw, "html": page(body)}
                item.setdefault("files", {})[rel] = pair

    rows.sort(key=lambda r: "核心 优先 候选 参考 别名 原则 暂缓".index(r[0]))
    decision_doc = [
        "# 技能选型记录",
        "",
        "以三阶段地图的 14 项为核心。其他入口仅评估，参考与别名不独立注册。优先、候选表示未来推荐顺序。原始文件链接均固定到本次评估提交。",
        "",
        "| 取舍 | 入口 | 作者 | 价值及限制 |",
        "|---|---|---|---|",
    ]
    decision_doc.extend(
        f"| {g} | [{n}]({url}) | {author} | {reason} |"
        for g, n, author, reason, url, _ in rows
    )
    (ROOT / "docs/skill-selection.md").write_text(
        "\n".join(decision_doc) + "\n", encoding="utf-8"
    )
    docs = {
        p: page(content("docs/" + p + ".md"))
        for p in ("installation", "architecture", "translation", "maintenance")
    }
    docs["changes"] = page(
        content("CHANGELOG.md") + "\n" + content("THIRD_PARTY_NOTICES.md")
    )
    payload = json.dumps(
        {
            "skills": entries,
            "choices": [
                dict(grade=g, name=n, author=author, reason=reason, url=url, source=key)
                for g, n, author, reason, url, key in rows
            ],
            "docs": docs,
            "repos": {key: src["repo"] for key, src in sources.items()},
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", r"\u003c")
    html = (
        content(TEMPLATES / "template.html")
        .replace("/* STYLE */", content(TEMPLATES / "site.css"))
        .replace("/* APP */", content(TEMPLATES / "app.js"))
        .replace("/* DATA */", payload)
    )
    (ROOT / "docs/index.html").write_text(html, encoding="utf-8")
    print(f"{len(entries)} skills · {len(rows)} decisions · docs/index.html")


if __name__ == "__main__":
    main()
