"""Compile the field guide into one offline HTML document."""

import json
import sys
from pathlib import Path

from markdown_it import MarkdownIt
from common import (
    verify_policy,
    ROOT,
    STAGES,
    catalog,
    lockfile,
    read,
    verify_review,
    verify_source,
)

sys.path.insert(0, str(ROOT))
from evals.routes import routes  # noqa: E402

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
            if entries.get(name, {}).get("source") == key:
                item = entries[name]
                record = dict(grade="核心", reason=item["summary"], stage=item["stage"])
            else:
                record = decisions[path]
            rows.append(
                dict(**record, name=name, author=author, url=prefix + path, source=key)
            )
    for name, item in entries.items():
        verify_policy(name, item, ROOT / "skills" / name)
        key = item["source"]
        item.update(
            author="Matt Pocock" if key == "mattpocock" else "Lauren Tan · Poteto",
            commit=sources[key]["commit"],
        )
        for rel, origin in item["documents"].items():
            k, path = origin.split("/", 1)
            src = sources[k]
            require_local = f"skills/{name}/{rel}"
            if require_local not in src["files"][path]["translation"]:
                raise ValueError("缺少来源映射 " + require_local)
            pair = {
                "path": path,
                "url": f"https://github.com/{src['repo']}/blob/{src['commit']}/{path}",
            }
            for lang, file in [
                ("zh", require_local),
                ("en", f"upstream/{origin}.orig"),
            ]:
                raw = content(file)
                body = raw.split("---\n", 2)[-1] if raw.startswith("---\n") else raw
                pair[lang] = {"raw": raw, "html": page(body)}
            item.setdefault("files", {})[rel] = pair

    rows.sort(key=lambda r: "核心 融合 优先 候选 参考 别名 原则 暂缓".index(r["grade"]))
    decision_doc = [
        "# 技能选型记录",
        "",
        "本仓库按主要用途划分阶段。跨阶段通用包括可在多个环节使用的工具与原则。本地 28 个入口中 24 个与主要来源同名，skills-help 融合两方推荐方法，verify、verification-kit、check-edge-cases 按职责重组。融合表示只提取适用方法。原始文件链接均固定到本次评估提交。",
        "",
        "| 阶段 | 取舍 | 入口 | 作者 | 价值及限制 |",
        "|---|---|---|---|---|",
    ]
    decision_doc.extend(
        f"| {STAGES[r['stage']]} | {r['grade']} | [{r['name']}]({r['url']}) | {r['author']} | {r['reason']} |"
        for r in rows
    )
    (ROOT / "docs/skill-selection.md").write_text(
        "\n".join(decision_doc) + "\n", encoding="utf-8"
    )
    docs = {
        p: page(content("docs/" + p + ".md"))
        for p in (
            "installation",
            "architecture",
            "translation",
            "maintenance",
            "evolution",
            "evaluation",
            "findings",
            "engineering-mode",
        )
    }
    docs["changes"] = page(
        content("CHANGELOG.md") + "\n" + content("THIRD_PARTY_NOTICES.md")
    )
    payload = json.dumps(
        {
            "skills": entries,
            "choices": rows,
            "stageNames": STAGES,
            "docs": docs,
            "evaluationRoutes": routes(),
            "reposAt": {key: src["commit"] for key, src in sources.items()},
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
