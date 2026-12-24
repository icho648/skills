"""Offline checks of the external source lock and cache, never of user projects."""

import hashlib
from evals import prepare, sample
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import sys
import csv

ROOT = Path(__file__).resolve().parents[1]


class ExternalSources(unittest.TestCase):
    def test_selection(self):
        sources = prepare.load_sources()
        self.assertEqual(sum(len(s["fixed"]) for s in sources.values()), 8)
        self.assertEqual(len(sources), 6)
        self.assertEqual(
            {p.name for p in (ROOT / "evals").iterdir() if p.is_file()},
            {
                "baseline.yaml",
                "sources.yaml",
                "README.md",
                "sample.py",
                "prepare.py",
                "__init__.py",
                "routes.py",
                "stage.py",
                "experiment.py",
            },
        )
        self.assertNotRegex(
            (ROOT / "evals/prepare.py").read_text(encoding="utf-8"),
            r"git push|requests\.|\.netrc|telemetry|GITHUB_TOKEN|subprocess",
        )
        for s in sources.values():
            for path in s["files"]:
                self.assertIn("/" + s["revision"] + "/", prepare.url_for(s, path))
        guide = (ROOT / "docs/findings.md").read_text(encoding="utf-8")

        for name in json.loads(
            (ROOT / "catalog/skills.json").read_text(encoding="utf-8")
        ):
            self.assertEqual(guide.count(f"| {name} |"), 1, name)

    def test_offline_and_corrupt_cache(self):
        s = prepare.load_sources()["review"]
        with (
            TemporaryDirectory() as tmp,
            patch.object(prepare.urllib.request, "urlopen") as get,
        ):
            d = Path(tmp).resolve()
            with self.assertRaises(FileNotFoundError):
                prepare.prepare(d, "review", s, True)
            get.assert_not_called()
            get.return_value = io.BytesIO(b"bad")
            with self.assertRaises(ValueError):
                prepare.prepare(d, "review", s)
            self.assertFalse(any(p.is_file() for p in d.rglob("*")))
            s["files"] = {"manifest.json": hashlib.sha256(b"ok").hexdigest()}
            get.return_value = io.BytesIO(b"ok")
            prepare.prepare(d, "review", s)
            get.reset_mock()
            prepare.prepare(d, "review", s, True)
            f = d / "review" / s["revision"] / "manifest.json"
            f.write_bytes(b"tampered")
            with self.assertRaises(ValueError):
                prepare.prepare(d, "review", s, True)
            get.assert_not_called()

    def test_drift_does_not_change_revision(self):
        with (
            TemporaryDirectory() as tmp,
            patch.object(
                sys, "argv", ["evals/prepare.py", "--cache", tmp, "--source", "multi"]
            ),
            patch.object(prepare, "remote", return_value="0" * 40),
            patch.object(prepare, "prepare") as run,
        ):
            old = prepare.LOCK.read_bytes()
            self.assertEqual(prepare.main(), 0)
            self.assertEqual(run.call_args.args[2], prepare.load_sources()["multi"])
            self.assertEqual(old, prepare.LOCK.read_bytes())

    def test_no_repository_cache(self):
        with (
            patch.object(
                sys, "argv", ["evals/prepare.py", "--cache", str(ROOT / "evals")]
            ),
            patch("sys.stderr", io.StringIO()),
            self.assertRaises(SystemExit),
        ):
            prepare.main()

    def test_deterministic_draw_and_reserve(self):
        sources = prepare.load_sources()
        s = sources["sb"]
        with TemporaryDirectory() as tmp:

            def draw(seed, excludes=()):
                return sample.draw({"sb": s}, Path(tmp), seed, excludes)["pairs"][0]

            a = draw("frozen")
            s["files"] = dict(reversed(list(s["files"].items())))
            self.assertEqual(a, draw("frozen"))
            self.assertNotIn(a["fixed"], [a["dynamic"], *a["reserve"]])
            self.assertGreater(len({draw(str(i))["dynamic"] for i in range(20)}), 1)
            b = draw("frozen", [a["dynamic"]])
            self.assertEqual(b["dynamic"], a["reserve"][0])
            self.assertEqual(b["fixed"], a["fixed"])
            with self.assertRaises(ValueError):
                draw("frozen", [a["dynamic"], *a["reserve"]])
            with self.assertRaises(ValueError):
                draw("  ")
            s["fixed"]["sb"] = "not-in-index"
            with self.assertRaises(ValueError):
                draw("frozen")

    def test_project_strata_read_metadata_only(self):
        s = prepare.load_sources()["poly"]
        with TemporaryDirectory() as tmp:
            cache = Path(tmp)
            folder = cache / "poly" / s["revision"]
            folder.mkdir(parents=True)
            with (folder / "test.csv").open(
                "w", newline="", encoding="utf-8"
            ) as stream:
                writer = csv.writer(stream)
                writer.writerow(["repo", "instance_id", "patch"])
                for project, task in s["fixed"].items():
                    for item in [task, task + "-other", task + "-other"]:
                        writer.writerow([project, item, "hidden"])
            plan = sample.draw({"poly": s}, cache, "one")
            self.assertEqual(len(plan["pairs"]), 3)
            for row in plan["pairs"]:
                self.assertEqual(row["dynamic"], row["fixed"] + "-other")
                self.assertEqual(row["eligible"], 1)
            self.assertNotIn("hidden", json.dumps(plan))

    def test_failed_preflight_never_emits_draw(self):
        with (
            TemporaryDirectory() as tmp,
            patch.object(
                sys,
                "argv",
                ["prepare.py", "--draw", "--offline", "--source", "sb", "--cache", tmp],
            ),
            patch("sys.stdout", io.StringIO()) as out,
            patch("sys.stderr", io.StringIO()),
        ):
            self.assertEqual(prepare.main(), 1)
            self.assertFalse(out.getvalue())
