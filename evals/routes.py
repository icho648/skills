"""One routing table shared by the maintainer skill, offline guide and sampler."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / ".agents/skills/eval-skills/references"


def routes():
    rows = {}
    lines = (GUIDE / "selection.md").read_text(encoding="utf-8").splitlines()
    for line in [ln for ln in lines if ln.startswith("|")][2:]:
        name, method, keys, goal, guard, evidence = [
            c.strip() for c in line.strip("|").split("|")
        ]
        if (
            name in rows
            or method not in set("ABCD")
            or not all((goal, guard, evidence))
        ):
            raise ValueError(f"选题表异常 {name}")
        rows[name] = dict(
            method=method,
            sources=[] if keys == "无" else keys.split(", "),
            goal=goal,
            guard=guard,
            evidence=evidence,
        )
    names = json.loads((ROOT / "catalog/skills.json").read_text(encoding="utf-8"))
    if names.keys() != rows.keys():
        raise ValueError("维护选题与分发清单不一致")
    return rows
