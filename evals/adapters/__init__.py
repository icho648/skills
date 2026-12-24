"""Convert six public sources into candidate inputs and separate evaluator records."""

from ast import literal_eval
import csv
import json
import hashlib
from pathlib import Path

from .materials import acquire


def records(path, field, ids):
    if path.suffix == ".csv":
        csv.field_size_limit(32 * 1024 * 1024)
        with path.open(encoding="utf-8", newline="") as f:
            return {r[field]: r for r in csv.DictReader(f) if r[field] in ids}
    if path.suffix == ".parquet":
        return {r[field]: r for r in parquet([path], field, ids)}
    if path.suffix == ".jsonl":
        with path.open(encoding="utf-8") as f:
            return {r[field]: r for r in map(json.loads, f) if r[field] in ids}
    raise ValueError(path)


def parquet(paths, field, ids):
    import duckdb

    if field not in {"instance_id", "initial_run_id"}:
        raise ValueError(field)
    with duckdb.connect(config={"autoinstall_known_extensions": False}) as con:
        result = con.execute(
            f"SELECT * FROM read_parquet(?) WHERE {field} IN (SELECT unnest(?))",
            [[str(p) for p in paths], sorted(ids)],
        )
        columns = [c[0] for c in result.description]
        return [dict(zip(columns, row)) for row in result.fetchall()]


def as_list(items):
    if isinstance(items, str):
        items = literal_eval(items)
    if not isinstance(items, list):
        raise ValueError("测试清单格式错误")
    return items


def engineering(r, key):
    poly = key == "poly"
    public = dict(
        prompt=r["problem_statement"], repo=r["repo"], commit=r["base_commit"]
    )
    private = dict(
        reference=r["patch"],
        tests=r["test_patch"],
        fail_to_pass=as_list(r["F2P" if poly else "FAIL_TO_PASS"]),
        pass_to_pass=as_list(r["P2P" if poly else "PASS_TO_PASS"]),
    )
    if poly:
        private.update(dockerfile=r["Dockerfile"], command=r["test_command"])
    else:
        public["attachments"] = r["image_assets"]["problem_statement"]
        private.update(
            image=r["image"], script=r["eval_script"], parser=r["log_parser"]
        )
    if not private["fail_to_pass"] or not public["prompt"].strip():
        raise ValueError(f"目标或题面缺失 {r['instance_id']}")
    return (
        public,
        private,
        "还需匹配的隔离项目、依赖及新旧版本校准。视觉题先核实题面附件。",
    )


def review(records, files):
    result = {}
    for path in files.values():
        gold = json.loads(path.read_text(encoding="utf-8"))
        pr = gold["pr"]
        task = (
            pr["repo"].removeprefix("https://github.com/") + "#" + str(pr["pr_number"])
        )
        if task not in records:
            continue
        row = records[task]
        if any(pr[k] != row[k] for k in ("base", "head", "repo")) or task in result:
            raise ValueError("审查参考与清单不一致")
        public = {k: row[k] for k in ("repo", "base", "head", "title", "body")}
        public["prompt"] = (
            "审查指定 base 与 head 之间的变更，说明有证据支持的问题和位置。"
        )
        result[task] = (
            public,
            dict(findings=gold["findings"]),
            "需获取对应变更并独立复核发现。未匹配参考项不自动判误报。",
        )
    return result


def takeover(index, files, ids):
    tasks = {i.split("/")[0] for i in ids}
    checkpoints = parquet([index], "instance_id", tasks)
    handoffs = parquet(
        [v for p, v in files.items() if p.startswith("data/handoffs/")],
        "instance_id",
        tasks,
    )
    runs = parquet(
        [v for p, v in files.items() if p.startswith("data/runs/")],
        "initial_run_id",
        {i.rsplit("/", 1)[0] for i in ids},
    )
    result = {}
    for cp in checkpoints:
        task = cp["initial_run_id"] + "/" + cp["checkpoint_id"]
        if task not in ids:
            continue
        relevant = {
            r["run_id"]
            for r in runs
            if r["initial_run_id"] == cp["initial_run_id"]
            and r["checkpoint_id"] == cp["checkpoint_id"]
        }
        # One example per view. Historical model outcomes never become new scores.
        views = {}
        for h in sorted(handoffs, key=lambda r: r["run_id"]):
            if h["run_id"] in relevant:
                views.setdefault(h["handoff_view"], h["rendered_prompt"])
        if not views:
            raise ValueError("找不到对应交接记录")
        result[task] = (
            dict(
                prompt="根据本组提供的现场与交接材料接续原任务。",
                instance=cp["instance_id"],
            ),
            dict(checkpoint=json.loads(cp["checkpoint_json"]), historical_views=views),
            "仅可分析轨迹。上游未发布工作区副本，须另行重建、核对现场并启动新会话。",
        )
    return result


def adapt(key, source, cache, ids, offline):
    folder = cache / key / source["revision"]
    path = folder / next(iter(source["files"]))
    files = acquire(cache, key, source, ids, offline)
    if key == "review":
        rows = {
            f"{r['nwo']}#{r['pr_number']}": r
            for r in json.loads(path.read_text(encoding="utf-8"))
        }
        return review({k: rows[k] for k in ids}, files)
    if key == "handoff":
        return takeover(path, files, ids)
    if key in ("poly", "multi"):
        rows = records(path, "instance_id", ids)
        return {i: engineering(rows[i], key) for i in ids}
    rows = records(path, "task_id", ids) if key == "together" else {}
    result = {}
    for task in ids:
        prefix = f"tasks/{task}/"
        paths = {p[len(prefix) :]: v for p, v in files.items() if p.startswith(prefix)}

        def content(rel):
            return paths[rel].read_text(encoding="utf-8")

        private = {
            "files": {k: str(v) for k, v in paths.items()},
            "digests": {
                k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in paths.items()
            },
        }
        if key == "sb":
            for rel in ("task.md", "verifier/test.sh", "verifier/test_outputs.py"):
                if paths[rel].read_bytes() != (folder / prefix / rel).read_bytes():
                    raise ValueError(f"版本不一致 {rel}")
            if not {"environment/Dockerfile", "oracle/solve.sh"} <= paths.keys():
                raise ValueError("缺少运行或校准文件")
            public = {"prompt": content("task.md").split("---\n", 2)[2].strip()}
            private["score"] = "/logs/verifier/reward.txt"
            need = "只部署核过的 environment，去除题目技能。先校准 oracle，核对命中项与 reward 文件。"
        elif key == "together":
            r = rows[task]
            public = dict(
                prompt=r["instruction"], repo=r["repo"], commit=r["base_commit"]
            )
            if public["prompt"].strip() != content("instruction.md").strip():
                raise ValueError("首轮请求与环境版本不一致")
            if not r["fail_to_pass"] and "tests/test_manifest.yaml" not in paths:
                raise ValueError("缺少多轮验收门禁")
            private.update(
                manifest=content("tests/test_manifest.yaml")
                if "tests/test_manifest.yaml" in paths
                else None,
                simulator=content("user_simulation_prompt.md"),
                image=r["docker_image"],
                verify=content("tests/test.sh"),
                goals=r["completeness_goals"],
                intents=r["oracle_intents"],
                fail_to_pass=r["fail_to_pass"],
                pass_to_pass=r["pass_to_pass"],
            )
            need = "需锁定反应式模拟器与运行镜像，只有首轮输入不能评多轮。"
        else:
            raise ValueError(key)
        result[task] = public, private, need
    return result


def reward(path):
    value = Path(path).read_text(encoding="utf-8").strip()
    if value not in ("1", "0", "1.0", "0.0"):
        raise ValueError("SkillsBench 评分缺失或无效")
    return float(value) == 1
