"""Prepare evaluator-only workspaces from reproducible draws, without launching agents."""

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
import tempfile

from .adapters import adapt
from .adapters.assets import attach
from .prepare import ROOT, fingerprints, load_sources, prepare
from .routes import routes
from .sample import draw


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        f.write("\n")


def check(plan, cache, sources):
    if plan["protocol"] != "v2" or plan["inputs"] != fingerprints():
        raise ValueError("协议或文件有变化，请使用原快照，不能直接混用")
    keys = {p["source"] for p in plan["pairs"]}
    route = routes()[plan["skill"]] if plan["skill"] else None
    if (
        not keys
        or not keys <= set(route["sources"] if route else sources)
        or plan["method"] not in list("ABCD")
    ):
        raise ValueError("选题范围无效")
    for key in keys:
        prepare(cache, key, sources[key], offline=True)
    rebuilt = draw({k: sources[k] for k in keys}, cache, plan["seed"], plan["exclude"])
    if rebuilt["pairs"] != plan["pairs"]:
        raise ValueError("清单与种子或锁定材料不一致")


def stage(plan, cache, out, offline=False, assets=False):
    cache = cache.expanduser().resolve()
    out = out.expanduser().resolve()
    if (
        cache.is_relative_to(ROOT)
        or out.is_relative_to(ROOT)
        or out.is_relative_to(cache)
    ):
        raise ValueError("缓存和输出需在仓库外且分开")
    if out.exists():
        raise FileExistsError(f"不可覆盖 {out}")
    sources = load_sources()
    check(plan, cache, sources)
    tasks = defaultdict(list)
    for pair in plan["pairs"]:
        for group in ("fixed", "dynamic"):
            tasks[pair["source"]].append((pair[group], group))
    out.parent.mkdir(parents=True, exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        work = Path(temp) / "stage"
        work.mkdir(mode=0o700)
        for key, pairs in tasks.items():
            ids = {i for i, _ in pairs}
            prepared = adapt(key, sources[key], cache, ids, offline)
            if prepared.keys() != ids or len(ids) != len(pairs):
                raise ValueError(f"{key} 题目缺失或重复")
            for task, group in pairs:
                public, private, need = prepared[task]
                ref = f"{key}-{group}-{len(results) + 1:02}"
                visible = work / "inputs" / ref / "task.json"
                hidden = work / "private" / ref / "judge.json"
                write(visible, public)
                write(hidden, private)
                extra = (
                    attach(public, key, cache, visible.parent, offline)
                    if assets
                    else {}
                )
                results.append(
                    dict(
                        assets=extra,
                        ref=ref,
                        source=key,
                        task=task,
                        group=group,
                        input_hash=hashlib.sha256(visible.read_bytes()).hexdigest(),
                        judge_hash=hashlib.sha256(hidden.read_bytes()).hexdigest(),
                        needs=need,
                    )
                )
        write(
            work / "manifest.json",
            dict(plan=plan, items=results, status="uncalibrated"),
        )
        work.rename(out)
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path)
    p.add_argument("--cache", type=Path, default=Path.home() / ".cache/skills-evals")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--offline", action="store_true")
    p.add_argument(
        "--assets", action="store_true", help="取题面截图和 PR 变更，首取记录摘要"
    )
    a = p.parse_args()
    try:
        rows = stage(
            json.loads(a.plan.read_text(encoding="utf-8")),
            a.cache,
            a.out,
            a.offline,
            a.assets,
        )
    except (ValueError, OSError, KeyError, ImportError, TypeError) as e:
        print(f"准备失败 · {e}", file=sys.stderr)
        return 1
    print(f"已准备 {len(rows)} 道题的输入与裁判资料。尚未校准，不代表可执行或已通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
