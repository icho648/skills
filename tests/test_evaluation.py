"""Offline protocol tests use transport fixtures, never benchmark questions."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml
from evals import experiment as ex, prepare, routes, stage
from evals.adapters import engineering, review
from evals.adapters import assets, materials


class Protocol(unittest.TestCase):
    def test_selection_policy(self):
        sources = prepare.load_sources()
        index = routes.routes()
        self.assertEqual(len(index), 28)
        self.assertTrue(
            all(set(s["sources"]) <= sources.keys() for s in index.values())
        )
        self.assertEqual(index["research"]["sources"], [])
        self.assertEqual(index["handoff"]["method"], "D")
        self.assertEqual(index["verification-kit"]["method"], "C")
        self.assertEqual(index["tdd"]["method"], "A")
        config = yaml.safe_load(
            (routes.GUIDE.parent / "agents/openai.yaml").read_text()
        )
        self.assertIs(config["policy"]["allow_implicit_invocation"], True)
        self.assertEqual(
            set(yaml.safe_load(materials.LOCK.read_text())),
            {"sb", "together", "handoff", "review"},
        )

    def test_unsupported_does_not_fetch(self):
        for params in (
            ["--skill", "research"],
            ["--skill", "tdd", "--source", "handoff"],
        ):
            with (
                patch("sys.argv", ["prepare", "--draw", *params]),
                patch("sys.stderr"),
                patch.object(prepare, "remote") as get,
                self.assertRaises(SystemExit),
            ):
                prepare.main()
            get.assert_not_called()

    def test_no_answer_in_input(self):
        r = dict(
            repo="unit",
            instance_id="fixture",
            problem_statement="request",
            base_commit="base",
            patch="gold",
            test_patch="tests",
            F2P="['target']",
            P2P="[]",
            Dockerfile="private",
            test_command="private",
        )
        public, judge, _ = engineering(r, "poly")
        self.assertEqual(set(public), {"repo", "commit", "prompt"})
        self.assertEqual(judge["fail_to_pass"], ["target"])
        r.update(
            FAIL_TO_PASS=["target"],
            PASS_TO_PASS=[],
            image_assets={"problem_statement": ["public"], "patch": ["gold"]},
            image="",
            eval_script="",
            log_parser="",
        )
        self.assertEqual(engineering(r, "multi")[0]["attachments"], ["public"])
        r.update(F2P="[]")
        with self.assertRaises(ValueError):
            engineering(r, "poly")

    def test_pr_identity(self):
        pr = dict(repo="https://github.com/x/y", pr_number=1, base="old", head="new")
        row = dict(pr, title="title", body="body")
        with TemporaryDirectory() as d:
            file = Path(d) / "pr.json"
            stage.write(file, dict(pr=pr, findings=["gold"]))
            self.assertNotIn(
                "findings", review({"x/y#1": row}, {"p": file})["x/y#1"][0]
            )
            row["base"] = "other"
            with self.assertRaises(ValueError):
                review({"x/y#1": row}, {"p": file})

    def test_offline_assets_and_integrity(self):
        with (
            TemporaryDirectory() as d,
            patch.object(assets, "read_url", return_value=b"\x89PNG\r\n\x1a\n") as get,
        ):
            tmp = Path(d).resolve()
            url = "https://user-images.githubusercontent.com/id/x.png"
            with self.assertRaises(ValueError):
                assets.attach(
                    {"attachments": ["http://localhost/"]}, "multi", tmp, tmp, False
                )
            with self.assertRaises(ValueError):
                assets.load(url, tmp, True)
            get.assert_not_called()
            assets.load(url, tmp, False)
            assets.load(url, tmp, True)
            get.assert_called_once()
            (tmp / materials.integrity(url.encode())).write_bytes(b"bad")
            with self.assertRaises(ValueError):
                assets.load(url, tmp, True)


class PairedTrials(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.ref = "sb-fixed-01"
        self.mock = patch.object(stage, "prepare")
        self.mock.start()
        self.addCleanup(self.mock.stop)
        cache = self.root / "cache"
        sources = prepare.load_sources()
        plan = prepare.draw({"sb": sources["sb"]}, cache, "fixture")
        plan.update(
            protocol="v2",
            method="B",
            skill=None,
            exclude=[],
            inputs=prepare.fingerprints(),
        )
        self.folder = self.root / "trial"

        def adapt(key, source, cache, ids, offline):
            return {i: ({"prompt": ""}, {"score": "reward"}, "") for i in ids}

        with patch.object(stage, "adapt", adapt):
            stage.stage(plan, cache, self.folder, offline=True)
            with self.assertRaises(FileExistsError):
                stage.stage(plan, cache, self.folder)
            plan["pairs"][0]["dynamic"] = "modified"
            with self.assertRaises(ValueError):
                stage.stage(plan, cache, self.root / "bad")
        self.spec = ex.schedule(self.folder, None)

    def write(self, index, **options):
        j = self.spec["jobs"][index]
        path = self.folder / "results" / j["trial"]
        data = dict(
            trial=j["trial"],
            kind="trial",
            calibrated=True,
            model="snapshot",
            environment="container",
            budget="equal",
            session=j["trial"],
            calibration="same",
            violations=[],
            goal=True,
            protected=True,
            checks_run=1,
        )
        data.update(options)
        stage.write(path / "result.json", data)
        for f in ("judge.log", "calibration.log", "trace.jsonl"):
            (path / f).write_text('{"fixture":true}\n')
        (path / "reward.txt").write_text(str(int(data["goal"])))
        return path

    def test_empty_and_partial_report(self):
        self.assertEqual(ex.report(self.folder, self.spec).count("未执行"), 4)
        self.write(0, goal=False)
        self.write(1)
        self.write(2, blocked="环境未准备")
        s = ex.report(self.folder, self.spec)
        self.assertIn("失败 | 通过 | 胜", s)
        self.assertIn("受阻", s)
        self.assertIn("暂不比较", s)

    def test_non_trials_and_bad_rewards(self):
        self.write(0, kind="calibration")
        p = self.write(1)
        (p / "reward.txt").write_text("0")
        self.write(2, checks_run=0)
        self.write(3, calibrated=False)
        self.assertEqual(ex.report(self.folder, self.spec).count("证据无效"), 4)

    def test_confounders(self):
        self.write(0, session="reused")
        self.write(1, session="reused")
        self.write(2)
        self.write(3, environment="not-same")
        s = ex.report(self.folder, self.spec)
        self.assertIn("会话重复", s)
        self.assertIn("条件不一致", s)

    def test_hard_violations(self):
        self.write(0)
        self.write(1, violations=["虚构验证"])
        s = ex.report(self.folder, self.spec)
        self.assertIn("通过 | 失败 | 负", s)
        self.assertIn("虚构验证", s)

    def test_modified_input(self):
        (self.folder / "inputs" / self.ref / "task.json").write_text("changed")
        with self.assertRaises(ValueError):
            ex.verify(self.folder, self.spec)

    def test_no_automatic_host(self):
        with patch.object(ex.subprocess, "run") as host:
            for cmd in ("plan", "report", "run"):
                with (
                    patch("sys.argv", ["experiment", cmd, str(self.folder)]),
                    patch("sys.stdout"),
                    patch("sys.stderr"),
                ):
                    if cmd == "run":
                        with self.assertRaises(SystemExit):
                            ex.main()
                    else:
                        self.assertEqual(ex.main(), 0)
            host.assert_not_called()

    def test_mismatched_modes(self):
        with self.assertRaises(ValueError):
            ex.schedule(self.folder, "relay")
        self.spec["jobs"][1]["trial"] = self.spec["jobs"][0]["trial"]
        with self.assertRaises(ValueError):
            ex.verify(self.folder, self.spec)

    def test_deployment_variants(self):
        from evals.adapters.profiles import profiles

        for contrast, (_, left, right) in ex.CONTRASTS.items():
            spec = dict(target="tdd", contrast=contrast, control=left, treatment=right)
            cfg = profiles(
                spec, previous=Path("tdd") if contrast == "version" else None
            )
            self.assertEqual(set(cfg), {left, right})
            self.assertNotIn("eval-skills", cfg[left]["skills"] + cfg[right]["skills"])
            if contrast in ("install", "engineering"):
                self.assertEqual(len(cfg[left]["skills"]), 0)
                self.assertEqual(len(cfg[right]["skills"]), 28)
                self.assertEqual(cfg[left]["append"], cfg[right]["append"])
            if contrast in ("remove", "relay"):
                self.assertEqual(
                    set(cfg[right]["skills"]) - set(cfg[left]["skills"]), {"tdd"}
                )

    def test_implicit_changes_only_target(self):
        from evals.adapters.profiles import export

        spec = dict(
            target="tdd",
            contrast="implicit",
            control="manual-only",
            treatment="conditional",
        )
        export(self.folder, spec)
        packages = spec["packages"]
        changed = [
            p
            for p, h in packages.items()
            if p.startswith("manual-only/")
            and packages[p.replace("manual-only/", "conditional/", 1)] != h
        ]
        self.assertEqual(
            set(changed),
            {
                "manual-only/skills/tdd/SKILL.md",
                "manual-only/skills/tdd/agents/openai.yaml",
            },
        )

    def test_external_host_only_by_explicit_run(self):
        args = ["experiment", "plan", str(self.folder)]
        with patch("sys.argv", args), patch("sys.stdout"):
            self.assertEqual(ex.main(), 0)
        host = self.root / "trusted-host"
        host.touch()
        args = ["experiment", "run", str(self.folder), "--host", str(host)]
        with (
            patch("sys.argv", args),
            patch("sys.stdout"),
            patch("sys.stderr"),
            patch.object(ex.subprocess, "run") as run,
        ):
            self.assertEqual(ex.main(), 0)
            self.assertEqual(ex.main(), 1)
            run.assert_called_once_with(
                [str(host), str(self.folder)], cwd=self.folder, check=True
            )
