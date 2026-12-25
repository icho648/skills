"""Validate distributable packages and their provenance without network access."""

import re
from pathlib import Path
from collections import Counter

import yaml
from markdown_it import MarkdownIt

from common import (
    CONDITIONAL,
    verify_policy,
    ROOT,
    STAGES,
    catalog,
    lockfile,
    read,
    verify_review,
    verify_source,
)

CORE = set(
    "in-your-own-words reframe sharpen grilling grill-with-docs to-questionnaire research prototype architect domain-modeling to-tickets arena tdd verify verification-kit check-edge-cases code-review blast-radius benchmark-checklist improve-codebase-architecture teach bro handoff ketchup retro correct no-prose skills-help".split()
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
    regrouped = {
        name
        for name, item in entries.items()
        if Path(item["demoRef"]).parent.name != name
    }
    require(
        regrouped == {"skills-help", "verify", "verification-kit", "check-edge-cases"},
        "重组入口偏差",
    )
    require(
        sum(len(v["inventory"]) for v in lock.values())
        == len(entries) - len(regrouped) + len(reviews),
        "上游清单不完整",
    )
    require(
        Counter(s["stage"] for s in entries.values())
        == {"design": 10, "implementation": 7, "review": 10, "shared": 1},
        "阶段偏差",
    )
    for key, item in [*entries.items(), *reviews.items()]:
        for field in ("tradeoff", "advice"):
            require(item.get(field, "").strip(), f"{key} 缺少取舍说明 {field}")
    require(
        {item.get("value") for item in entries.values()}
        == {"工程保障", "项目认知", "专项能力", "个人工作习惯"},
        "技能价值分类不完整",
    )
    require(
        {item.get("manualPhase") for item in entries.values()}
        == {"澄清需求", "调研与设计", "开发与重构", "审查与验收", "交接与复盘", "随时可用"},
        "手动调用区域不完整",
    )
    for name, item in entries.items():
        require(item.get("when", "").strip(), f"{name} 缺少手动调用时机")
        require(item.get("valueReason", "").strip(), f"{name} 缺少价值说明")
        for field in ("title", "summary", "example", "response", "demoRef", "credit"):
            require(item.get(field, "").strip(), f"{name} 缺少展示内容 {field}")
    for path, record in reviews.items():
        require(record.get("stage") in STAGES, f"{path} 缺少有效的选型阶段")
        require(
            record.get("grade")
            in {"优先", "候选", "参考", "别名", "原则", "暂缓", "融合"}
            and record.get("reason", "").strip(),
            f"{path} 缺少选型结论或说明",
        )
    packages = ROOT / "skills"
    maintainer = ROOT / ".agents/skills/eval-skills"
    header = (maintainer / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)
    require(len(header) == 3 and not header[0], "维护入口头部异常")
    meta = yaml.safe_load(header[1])
    policy = yaml.safe_load(
        (maintainer / "agents/openai.yaml").read_text(encoding="utf-8")
    )
    require(
        meta.get("name") == "eval-skills"
        and meta.get("disable-model-invocation") is False
        and policy["policy"]["allow_implicit_invocation"] is True
        and all(s in meta["description"] for s in ("本仓库", "不触发", "技能"))
        and "eval-skills" not in entries,
        "维护入口必须隔离且按本仓库维护意图匹配",
    )
    require(
        {
            p.relative_to(ROOT).as_posix()
            for p in ROOT.rglob("SKILL.md")
            if ".venv" not in p.parts
        }
        == {"skills/" + n + "/SKILL.md" for n in entries}
        | {".agents/skills/eval-skills/SKILL.md"},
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
                    f"skills/{name}/SKILL.md" in src["files"][path]["translation"],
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
            else:
                for local in targets:
                    content = (ROOT / local).read_text(encoding="utf-8")
                    require(
                        re.search("[一-鿿]", content)
                        and "待翻译" not in content
                        and "undefined" not in content,
                        local,
                    )
            expected.update(targets)
    require(originals == set((ROOT / "upstream").rglob("*.orig")), "原件清单不一致")
    require(decisions == set(reviews), "选型记录缺失或过期")
    for path, record in reviews.items():
        related = {
            n
            for n, item in entries.items()
            if any(
                s.split("/", 1)[1] == path
                or s.split("/", 1)[1].startswith(
                    path.removesuffix("SKILL.md") + "playbooks/"
                )
                for s in item["origins"]
            )
        }
        require(
            set(record.get("usedBy", [])) == related
            and bool(related) == (record["grade"] == "融合"),
            path,
        )
    for n, item in entries.items():
        base = packages / n
        verify_policy(n, item, base)
        docs = item["documents"]
        require(
            set(docs) == {p.relative_to(base).as_posix() for p in base.rglob("*.md")},
            n + " 参考清单",
        )
        require(
            docs["SKILL.md"]
            == item["origins"][0]
            == item["source"] + "/" + item["demoRef"],
            n + " 主来源",
        )
        for rel, origin in [*docs.items(), *(("SKILL.md", a) for a in item["origins"])]:
            key, path = origin.split("/", 1)
            require(
                f"skills/{n}/{rel}" in lock[key]["files"][path]["translation"], origin
            )
            lic = ("pstack/" if key == "poteto" else "") + "LICENSE"
            require(
                any(
                    x.startswith(f"skills/{n}/LICENSE")
                    for x in lock[key]["files"][lic]["translation"]
                ),
                n + " 许可",
            )
        text = (base / "SKILL.md").read_text(encoding="utf-8")
        start, front, body = text.split("---\n", 2)
        meta = yaml.safe_load(front)
        require(
            not start
            and meta["name"] == n
            and meta["disable-model-invocation"] is (n not in CONDITIONAL),
            n,
        )
        require(
            re.search("[一-鿿]", meta["description"]) and re.search("[一-鿿]", body), n
        )
        if n in CONDITIONAL:
            require(
                not any(
                    t in body
                    for t in (
                        "仅显式调用",
                        "只有用户点名",
                        "仅在用户点名",
                        "仅在用户明确点名",
                        "仅在用户显式调用本技能时执行",
                        "仅在用户明确调用时执行",
                    )
                ),
                n + " 仍要求显式点名",
            )
        policy = base / "agents/openai.yaml"
        require(
            yaml.safe_load(policy.read_text(encoding="utf-8"))["policy"][
                "allow_implicit_invocation"
            ]
            is (n in CONDITIONAL),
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
    guide = (packages / "skills-help/SKILL.md").read_text(encoding="utf-8")
    for n in CORE - {"skills-help"}:
        require(f"`{n}`" in guide, f"skills-help 未覆盖 {n}")
    for n, terms in {
        "skills-help": [
            "仅手动调用",
            "不切换模型",
            "不派发任务",
            "不需要专门技能",
            "不代表全部已安装",
        ],
        "grill-with-docs": ["跨会话", "下游决定", "不自动创建工单"],
        "verify": [
            "直接核对最终内容",
            "强制门禁",
            "零匹配",
            "references/edge-cases.md",
            "references/verification-gaps.md",
            "可信旧基准",
            "不自行更新基准",
            "放宽阈值",
            "实机结论",
            "check-edge-cases",
            "已有审查证据",
        ],
        "check-edge-cases": ["本轮 `verify`", "不递归派发", "最小反例", "已有等价验证"],
        "prototype": ["隔离运行", "关键分歧"],
        "architect": ["有实质分歧", "无需强凑"],
        "correct": ["两个独立实例", "同一根因"],
        "retro": ["仅在任务收尾", "不扫历史"],
        "research": ["仅在用户主动"],
    }.items():
        body = (packages / n / "SKILL.md").read_text(encoding="utf-8")
        require(all(t in body for t in terms), n + " 缺失关键约束")
    require(
        len(
            {
                (packages / n / "references/measurement.md").read_bytes()
                for n in ("verify", "verification-kit", "benchmark-checklist")
            }
        )
        == 1,
        "测量规则副本漂移",
    )
    for doc in [
        ROOT / "README.md",
        ROOT / "evals/README.md",
        ROOT / "evals/adapters/README.md",
        maintainer / "SKILL.md",
        *(maintainer / "references").glob("*.md"),
        *(ROOT / "docs").glob("*.md"),
    ]:
        if doc.exists():
            links(doc, ROOT)
    print(
        f"通过 · {len(entries)} 个入口（{len(CONDITIONAL)} 个条件式自动） · 1 个仓库维护入口（条件自动） · {len(originals)} 份英文原件 · {len(decisions)} 项非独立上游记录"
    )


if __name__ == "__main__":
    validate()
