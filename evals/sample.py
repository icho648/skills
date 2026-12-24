"""Choose task IDs only. No models, project checkouts, graders or runner credentials."""

import csv
import hashlib
import json


def parquet(path, query):
    try:
        import duckdb
    except ImportError as exc:
        raise ValueError("读取 Parquet 需先安装 duckdb，见 evals/README.md") from exc
    with duckdb.connect(config={"autoinstall_known_extensions": False}) as conn:
        return [row[0] for row in conn.execute(query, [str(path)]).fetchall()]


def pools(key, source, folder):
    path = folder / next(iter(source["files"]))
    if key == "poly":
        # Some patches exceed the CSV parser's default field size.
        csv.field_size_limit(32 * 1024 * 1024)
        groups = source["projects"]
        slots = {group: [] for group in groups}
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row["repo"] in slots:
                    slots[row["repo"]].append(row["instance_id"])
        return slots
    if key == "sb":
        ids = [p.split("/")[1] for p in source["files"] if p.endswith("/task.md")]
    elif key == "multi":
        ids = parquet(path, "SELECT instance_id FROM read_parquet(?)")
    elif key == "handoff":
        # One checkpoint per underlying issue avoids drawing two views of one task.
        ids = parquet(
            path,
            """SELECT initial_run_id || '/' || checkpoint_id
                   FROM read_parquet(?) WHERE predecessor='qwen'
                   AND checkpoint_kind='post_first_validation_result'""",
        )
    elif key == "review":
        ids = [
            f"{r['nwo']}#{r['pr_number']}"
            for r in json.loads(path.read_text(encoding="utf-8"))
            if r["language"] in ("JavaScript", "TypeScript")
        ]
    elif key == "together":
        with path.open(encoding="utf-8") as f:
            ids = [
                r["task_id"]
                for r in map(json.loads, f)
                if r["scoring_tier"] == "swerebench" and r["num_user_intents"] > 1
            ]
    else:
        raise ValueError(f"未知来源 {key}")
    return {key: ids}


def rank(ids, seed, slot):
    def score(task):
        return hashlib.sha256(f"{seed}\n{slot}\n{task}".encode()).digest()

    return sorted(set(ids), key=score)


def draw(sources, cache, seed, exclude=()):
    if not seed.strip():
        raise ValueError("缺少本轮种子")
    rows = []
    for key, s in sorted(sources.items()):
        slots = pools(key, s, cache / key / s["revision"])
        if slots.keys() != s["fixed"].keys():
            raise ValueError(f"{key} 分层不一致")
        for slot, ids in slots.items():
            fixed = s["fixed"][slot]
            if fixed not in ids:
                raise ValueError(f"{slot} 找不到基准题 {fixed}")
            order = rank(set(ids) - {fixed} - set(exclude), seed, slot)
            if not order:
                raise ValueError(f"{slot} 没有可抽取的任务")
            rows.append(
                dict(
                    source=key,
                    revision=s["revision"],
                    slot=slot,
                    fixed=fixed,
                    dynamic=order[0],
                    reserve=order[1:3],
                    eligible=len(order),
                )
            )
    return {"seed": seed, "pairs": rows}
