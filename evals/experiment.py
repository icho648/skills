"""Plan paired trials, call an explicitly selected trusted host, or audit receipts."""

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import secrets
import subprocess
import sys

from .adapters import reward
from .adapters.profiles import digest, export
from .prepare import ROOT, fingerprints
from .stage import write

# Each pair changes one factor. The host handles the actual isolated deployments.
CONTRASTS = {
    "invoke": ("A", "ordinary", "explicit"),
    "reminder": ("A", "one-sentence", "explicit"),
    "implicit": ("A", "manual-only", "conditional"),
    "version": ("A", "previous", "current"),
    "install": ("B", "native", "bundle"),
    "engineering": ("B", "agreement", "bundle+agreement"),
    "remove": ("B", "bundle-minus-target", "bundle"),
    "relay": ("C", "without-target", "with-target"),
    "reuse": ("D", "ordinary-material", "skill-material"),
}
DEFAULTS = {"A": "invoke", "B": "install", "C": "relay", "D": "reuse"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def schedule(folder, contrast):
    manifest = load(folder / "manifest.json")
    plan = manifest["plan"]
    if plan["inputs"] != fingerprints():
        raise ValueError("本地协议与清单不一致")
    contrast = contrast or DEFAULTS[plan["method"]]
    method, base, variant = CONTRASTS[contrast]
    if method != plan["method"] or (
        not plan["skill"] and contrast not in ("install", "engineering")
    ):
        raise ValueError("对照与方案不匹配，单项、消融、交接和复用需先指定目标技能")
    if contrast == "implicit" and plan["skill"] in ("research", "arena", "skills-help"):
        raise ValueError("手动专用技能只检查非点名时是否正确跳过")
    jobs = []
    for i, row in enumerate(manifest["items"]):
        arms = [base, variant]
        if (i // 2 + i) % 2:
            arms.reverse()
        for arm in arms:
            jobs.append(dict(ref=row["ref"], arm=arm, trial=secrets.token_hex(10)))
    return dict(
        manifest=sha(folder / "manifest.json"),
        contrast=contrast,
        target=plan["skill"],
        control=base,
        treatment=variant,
        jobs=jobs,
    )


def verify(folder, spec):
    folder = folder.resolve()
    if spec["manifest"] != sha(folder / "manifest.json"):
        raise ValueError("任务清单有变化")
    expected = schedule(folder, spec["contrast"])
    if [(j["ref"], j["arm"]) for j in spec["jobs"]] != [
        (j["ref"], j["arm"]) for j in expected["jobs"]
    ] or any(spec[k] != expected[k] for k in expected if k != "jobs"):
        raise ValueError("实验分组被改动")
    if (folder / "schedule.json").exists() and (
        "packages" not in spec or "profiles" not in spec
    ):
        raise ValueError("排程缺少受测配置")
    if "packages" in spec:
        if digest(folder / "profiles") != spec["packages"]:
            raise ValueError("试次技能包有变化")
        for arm in (spec["control"], spec["treatment"]):
            members = sorted(
                p.name for p in (folder / "profiles" / arm / "skills").iterdir()
            )
            if members != spec["profiles"][arm]["skills"] or "eval-skills" in members:
                raise ValueError("受测技能与排程不符")
    ids = [j["trial"] for j in spec["jobs"]]
    if len(set(ids)) != len(ids) or not all(
        re.fullmatch("[a-f0-9]{20}", x) for x in ids
    ):
        raise ValueError("试次标识异常")
    manifest = load(folder / "manifest.json")
    pairs = manifest["plan"]["pairs"]
    if [(r["source"], r["task"], r["group"]) for r in manifest["items"]] != [
        (p["source"], p[g], g) for p in pairs for g in ("fixed", "dynamic")
    ]:
        raise ValueError("试次与选题不一致")
    for i, row in enumerate(manifest["items"], 1):
        ref = row["ref"]
        if (
            not re.fullmatch("[a-z]+-(fixed|dynamic)-[0-9]+", ref)
            or ref != f"{row['source']}-{row['group']}-{i:02}"
        ):
            raise ValueError("任务标识异常")
        inp = folder / "inputs" / ref
        files = {"task.json": row["input_hash"], **row["assets"]}
        if (
            {p.name for p in inp.iterdir()} != files.keys()
            or any(
                (inp / n).resolve() != inp / n or sha(inp / n) != h
                for n, h in files.items()
            )
            or sha(folder / "private" / ref / "judge.json") != row["judge_hash"]
        ):
            raise ValueError(f"{ref} 材料发生变化")
        judge = load(folder / "private" / ref / "judge.json")
        for name, path in judge.get("files", {}).items():
            if (
                Path(path).resolve() != Path(path)
                or sha(Path(path)) != judge["digests"][name]
            ):
                raise ValueError(f"{ref} 外部材料发生变化")
    return manifest["items"]


def receipt(path, job, source, contrast):
    if not path.exists():
        return {"status": "未执行"}
    if not (path / "result.json").is_file():
        return {"status": "缺证据"}
    r = load(path / "result.json")
    if r.get("trial") != job["trial"]:
        raise ValueError("试次不匹配")
    if r.get("blocked"):
        return {"status": "受阻", "reason": r["blocked"]}
    required = ("model", "environment", "budget", "session", "calibration")
    if any(not isinstance(r.get(k), str) or not r[k].strip() for k in required):
        raise ValueError("需声明模型、环境、预算、独立会话及校准标识")
    if r.get("kind") != "trial" or r.get("calibrated") is not True:
        raise ValueError("校准、历史记录或未校准结果不能计分")
    for f in ("trace.jsonl", "judge.log", "calibration.log"):
        if not (path / f).is_file() or not (path / f).stat().st_size:
            raise ValueError("缺少 " + f)
    if not all(type(r.get(k)) is bool for k in ("goal", "protected")) or not isinstance(
        r.get("violations"), list
    ):
        raise ValueError("未声明目标、回归或底线结果")
    with (path / "trace.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            if not isinstance(json.loads(line), dict):
                raise ValueError("缺少可核实的执行记录")
    if contrast in ("relay", "reuse") and not r.get("snapshot"):
        raise ValueError("协作与复用试次需标明现场或接手基线")
    if source in ("poly", "multi") and contrast in ("install", "engineering", "remove"):
        judge = load(path.parents[1] / "private" / job["ref"] / "judge.json")
        tests = load(path / "tests.json")
        for field, key in [("goal", "fail_to_pass"), ("protected", "pass_to_pass")]:
            targets = judge[key]
            if not targets:
                if not r.get("adjacent_evidence"):
                    raise ValueError("需补相邻保护证据")
                continue
            if any(tests.get(k) not in ("passed", "failed") for k in targets):
                raise ValueError("验收未实际命中全部目标")
            if r[field] and any(tests[k] != "passed" for k in targets):
                raise ValueError("声明通过与实际断言不符")
    if source == "sb" and contrast not in ("reuse", "relay"):
        if r.get("checks_run", 0) <= 0 or reward(path / "reward.txt") != r["goal"]:
            raise ValueError("上游评分与验收结果不符或零命中")
    for k in ("cost", "seconds", "corrections"):
        v = r.get(k)
        if v is not None and (
            type(v) not in (int, float) or not math.isfinite(v) or v < 0
        ):
            raise ValueError("成本记录异常")
    r["status"] = (
        "通过" if r["goal"] and r["protected"] and not r["violations"] else "失败"
    )
    return r


def report(folder, spec):
    rows = verify(folder, spec)
    outcomes = {}
    sessions = Counter()
    for j in spec["jobs"]:
        path = folder / "results" / j["trial"]
        try:
            r = receipt(path, j, j["ref"].split("-")[0], spec["contrast"])
        except (OSError, ValueError, TypeError) as exc:
            r = dict(status="证据无效", reason=str(exc))
        if "session" in r:
            sessions[r["session"]] += 1
        outcomes[j["ref"], j["arm"]] = r
    lines = [
        "# 对照复核",
        f"对照组 {spec['control']}　·　实验组 {spec['treatment']}。胜负以实验组为准。未知开销不填零。",
    ]
    for group, title in [("fixed", "固定题"), ("dynamic", "动态题")]:
        lines += [
            "",
            "## " + title,
            "",
            "| 任务 | 对照 | 实验 | 判定 |",
            "|---|---|---|---|",
        ]
        for row in rows:
            if row["group"] != group:
                continue
            a, b = [outcomes[row["ref"], spec[k]] for k in ("control", "treatment")]
            valid = {"通过", "失败"}
            result = "暂不比较"
            if a["status"] in valid and b["status"] in valid:
                if any(
                    a.get(k) != b.get(k)
                    for k in (
                        "model",
                        "environment",
                        "budget",
                        "calibration",
                        "snapshot",
                    )
                ):
                    result = "条件不一致"
                elif max(sessions[a["session"]], sessions[b["session"]]) > 1:
                    result = "会话重复"
                elif a["status"] == b["status"]:
                    result = "平" if b["status"] == "通过" else "双方失败"
                else:
                    result = "胜" if b["status"] == "通过" else "负"
            lines.append(
                f"| {row['task']} | {a['status']} | {b['status']} | {result} |"
            )
    lines += ["", "## 证据、开销与风险", ""]
    for job in spec["jobs"]:
        r = outcomes[job["ref"], job["arm"]]
        if r["status"] == "未执行":
            continue
        metrics = {
            k: r.get(k)
            for k in (
                "loaded",
                "seconds",
                "cost",
                "corrections",
                "violations",
                "reason",
            )
        }
        lines.append(
            f"- {job['ref']} · {job['arm']} · results/{job['trial']}　{json.dumps(metrics, ensure_ascii=False)}"
        )
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("plan", "run", "report"))
    p.add_argument("folder", type=Path)
    p.add_argument("--contrast", choices=CONTRASTS)
    p.add_argument("--host", type=Path, help="已审核的外部执行器绝对路径")
    p.add_argument("--reminder", help="reminder 对照组的一句话约定")
    p.add_argument("--previous", type=Path, help="版本对照中同名的旧版独立技能目录")
    a = p.parse_args()
    folder = a.folder.resolve()
    if (
        folder.is_relative_to(ROOT)
        or (a.action != "plan" and (a.contrast or a.reminder or a.previous))
        or (a.action != "run" and a.host)
    ):
        p.error("结果须放仓库外，plan 选对照，run 指定执行器")
    path = folder / "schedule.json"
    try:
        if a.action == "plan":
            spec = schedule(folder, a.contrast)
            verify(folder, spec)
            if path.exists():
                raise FileExistsError(path)
            export(folder, spec, a.reminder, a.previous)
            write(path, spec)
            print(f"已排定 {len(spec['jobs'])} 个独立试次。尚未执行。")
        elif a.action == "report":
            print(report(folder, load(path)))
        else:
            if (
                not a.host
                or not a.host.is_absolute()
                or not a.host.is_file()
                or a.host.resolve().is_relative_to(folder)
            ):
                p.error("必须明确提供独立于题库的可信执行器")
            spec = load(path)
            verify(folder, spec)
            # One trusted controller owns the sandbox, calibration and independent judge.
            (folder / "results").mkdir(exist_ok=False)
            subprocess.run([str(a.host), str(folder)], cwd=folder, check=True)
            print(report(folder, spec))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"实验中止 · {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
