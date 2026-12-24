# ruff: noqa: E402
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import common
import install
import upstream
import validate


class Packages(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.target = self.home / "技能 space"

    def run_cli(self, *args, remove=False, fail=False):
        env = dict(
            os.environ,
            HOME=str(self.home),
            USERPROFILE=str(self.home),
            PYTHONUTF8="1",
            PYTHONDONTWRITEBYTECODE="1",
        )
        script = "uninstall.py" if remove else "install.py"
        result = subprocess.run(
            [
                sys.executable,
                ROOT / "scripts" / script,
                "--target",
                "~/技能 space",
                *args,
            ],
            cwd=self.home,
            capture_output=True,
            env=env,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode != 0, fail, result.stderr)
        return result.stdout

    def test_contents_and_links(self):
        validate.validate()

    def test_review_and_readme_match_catalog(self):
        guide = (ROOT / "docs/evolution.md").read_text(encoding="utf-8")
        overview = (ROOT / "README.md").read_text(encoding="utf-8")
        for name, item in common.catalog().items():
            self.assertEqual(guide.count("| " + name + " |"), 1, name)
            row = next(
                line for line in overview.splitlines() if f"[{name}](skills/" in line
            )
            self.assertTrue(row.endswith("| " + item["trigger"] + " |"), name)

    def test_dry_run(self):
        self.assertEqual(len(self.run_cli("--dry-run").splitlines()), 28)
        self.assertFalse(self.target.exists())

    def test_maintainer_not_distributed(self):
        self.run_cli("--skill", "eval-skills", fail=True)
        self.assertFalse(self.target.exists())
        self.run_cli()
        self.assertEqual({p.name for p in self.target.iterdir()}, set(common.catalog()))
        self.assertFalse((self.target / "eval-skills").exists())

    def test_standalone_verify(self):
        self.run_cli("--skill", "verify")
        folder = self.target / "verify"
        self.assertEqual(list(self.target.iterdir()), [folder])
        body = (folder / "SKILL.md").read_text(encoding="utf-8")
        for ref, terms in {
            "edge-cases": ("隔离重放", "同一路径只安排一次", "候选反例与实际复现"),
            "verification-gaps": ("只读诊断", "每轮最多联动一次", "撤回对应通过结论"),
            "review-dispatch": ("独立审查", "不递归派发"),
            "measurement": ("测量",),
            "report": ("证据",),
        }.items():
            rel = f"references/{ref}.md"
            self.assertIn(f"]({rel})", body)
            content = (folder / rel).read_text(encoding="utf-8")
            for term in terms:
                self.assertIn(term, content)

    def test_standalone_help(self):
        self.assertEqual(
            self.run_cli("--stage", "shared", "--dry-run"),
            self.run_cli("--skill", "skills-help", "--dry-run"),
        )
        self.run_cli("--skill", "skills-help")
        folder = self.target / "skills-help"
        self.assertEqual(list(self.target.iterdir()), [folder])
        for author in ("Matt", "Poteto"):
            self.assertTrue((folder / f"LICENSE-{author}").is_file())
        common.verify_policy("skills-help", common.catalog()["skills-help"], folder)

    def test_round_trip(self):
        self.target.mkdir()
        rules = self.target / "AGENTS.md"
        rules.write_text("untouched")
        (self.target / "elsewhere").mkdir()
        self.run_cli()
        self.assertEqual(len(list(self.target.rglob("SKILL.md"))), 28)
        before = install.snapshot(self.target)
        self.assertIn("无变更", self.run_cli())
        self.assertEqual(before, install.snapshot(self.target))
        for name in common.catalog():
            folder = self.target / name
            self.assertEqual(
                install.owned(folder), install.snapshot(ROOT / "skills" / name)
            )
            for file in folder.rglob("*.md"):
                validate.links(file, folder)
        self.run_cli(remove=True)
        self.assertEqual(set(self.target.iterdir()), {rules, self.target / "elsewhere"})
        self.assertEqual(rules.read_text(), "untouched")

    def test_policy_and_old_entries(self):
        entries = common.catalog()
        self.assertEqual(
            set(entries) - common.CONDITIONAL, {"research", "arena", "skills-help"}
        )
        self.assertEqual(
            common.WORKFLOW,
            set("domain-modeling prototype architect tdd verify correct retro".split()),
        )
        self.assertEqual(
            common.HANDOFF,
            set("code-review blast-radius verification-kit check-edge-cases".split()),
        )
        self.assertEqual(len(common.INTENT), 14)
        self.assertEqual(
            sum(len(names) for names, _ in common.POLICIES.values()), len(entries)
        )
        preview = self.run_cli("--dry-run")
        for name, item in entries.items():
            self.assertIn(item["trigger"], preview)
            folder = ROOT / "skills" / name
            for kind in common.POLICIES:
                if kind != item["invocation"]:
                    with self.assertRaises(ValueError):
                        common.verify_policy(name, dict(item, invocation=kind), folder)
        self.run_cli()
        for name in entries:
            folder = self.target / name
            rule = folder / "agents/openai.yaml"
            original = rule.read_bytes()
            wrong = "false" if name in common.CONDITIONAL else "true"
            rule.write_text("policy:\n  allow_implicit_invocation: " + wrong + "\n")
            with self.assertRaises(ValueError):
                common.verify_policy(name, common.catalog()[name], folder)
            rule.write_bytes(original)
            doc = folder / "SKILL.md"
            body = doc.read_text(encoding="utf-8")
            doc.write_text(
                body.replace(
                    "disable-model-invocation: " + wrong,
                    "disable-model-invocation: "
                    + ("true" if wrong == "false" else "false"),
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                common.verify_policy(name, entries[name], folder)
        for name in ("to-spec", "create-verification-skill"):
            legacy = self.target / name
            legacy.mkdir()
            (legacy / "SKILL.md").write_text("legacy")
            self.run_cli("--skill", name, remove=True, fail=True)
            (legacy / install.MARK).write_text(
                json.dumps(
                    dict(owner=install.OWNER, name=name, files=install.snapshot(legacy))
                )
            )
            self.run_cli("--skill", name, remove=True)
            self.assertFalse(legacy.exists())

    def test_select_and_upgrade(self):
        self.run_cli("--stage", "design")
        self.assertEqual(len(list(self.target.iterdir())), 10)
        self.run_cli("--skill", "retro", "--skill", "tdd")
        self.assertTrue((self.target / "retro/LICENSE-Matt").exists())
        folder = self.target / "tdd"
        file = folder / "tests.md"
        file.write_text("old version")
        meta = folder / install.MARK
        old = json.loads(meta.read_text())
        old["files"] = install.snapshot(folder)
        meta.write_text(json.dumps(old))
        self.assertIn("升级", self.run_cli("--skill", "tdd"))
        self.assertEqual(file.read_bytes(), (ROOT / "skills/tdd/tests.md").read_bytes())
        self.run_cli("--skill", "tdd", remove=True)
        self.assertFalse(folder.exists())
        self.assertTrue((self.target / "retro").exists())

    def test_conflict_stops_whole_batch(self):
        conflict = self.target / "retro"
        conflict.mkdir(parents=True)
        self.run_cli(fail=True)
        self.assertEqual(list(self.target.iterdir()), [conflict])
        self.run_cli(remove=True)
        self.assertTrue(conflict.exists())

    def test_modified_and_extra_files_survive(self):
        self.run_cli("--skill", "grilling")
        folder = self.target / "grilling"
        extra = folder / "notes"
        extra.write_text("mine")
        self.run_cli(remove=True, fail=True)
        self.assertEqual(extra.read_text(), "mine")
        extra.unlink()
        entry = folder / "SKILL.md"
        entry.write_text("edits")
        self.run_cli(fail=True)
        self.run_cli(remove=True, fail=True)
        self.assertEqual(entry.read_text(), "edits")

    def test_link_conflict(self):
        folder = self.home / "mine"
        folder.mkdir()
        self.target.mkdir()
        try:
            (self.target / "bro").symlink_to(folder, target_is_directory=True)
        except OSError:
            self.skipTest("OS does not allow symlinks")
        self.run_cli("--skill", "bro", fail=True)
        self.assertFalse(list(folder.iterdir()))

    def test_install_rollback(self):
        real = Path.rename

        def fail_second(path, to):
            if to == self.target / "bro":
                raise OSError("simulated failure")
            return real(path, to)

        with patch.object(Path, "rename", fail_second), self.assertRaises(OSError):
            install.apply(
                self.target,
                [
                    (n, None, install.snapshot(ROOT / "skills" / n))
                    for n in ("tdd", "bro")
                ],
            )
        self.assertFalse(list(self.target.iterdir()))

    def test_source_allowlist(self):
        for url in ["file:///tmp", "attacker/repo", "cursor/plugins/../other"]:
            lock = common.lockfile()
            lock["poteto"]["repo"] = url
            with (
                patch.object(common, "read", return_value=lock),
                self.assertRaises(ValueError),
            ):
                common.lockfile()
        for p in ["../data", "a/../../b", "/tmp/x", "C:/a", "a\\b", "a//b"]:
            with self.assertRaises(ValueError):
                common.safe(p)

    def test_no_credentials_or_push(self):
        with (
            patch.dict(os.environ, {"GITHUB_TOKEN": "dummy", "GIT_ASKPASS": "dummy"}),
            patch.object(subprocess, "check_output", return_value=b"test") as call,
        ):
            upstream.git(self.home, "rev-parse", "HEAD")
        env = call.call_args.kwargs["env"]
        self.assertNotIn("GITHUB_TOKEN", env)
        self.assertNotIn("GIT_ASKPASS", env)
        self.assertEqual(env["GIT_TERMINAL_PROMPT"], "0")
        self.assertEqual(env["GIT_ALLOW_PROTOCOL"], "https")
        self.assertIn("http.followRedirects=false", call.call_args.args[0])
        for script in (ROOT / "scripts").glob("*.py"):
            text = script.read_text(encoding="utf-8")
            self.assertNotRegex(
                text,
                r"git push|requests\.|urllib.request|\.netrc|telemetry|GITHUB_TOKEN",
            )

    def test_bad_hash_and_stale(self):
        source = common.lockfile()["poteto"]
        first = next(iter(source["files"].values()))
        first["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            common.verify_source("poteto", source)
        first["status"] = "needs-review"
        with self.assertRaises(ValueError):
            common.verify_review(source)

    def test_diff_detects_version_and_paths(self):
        source = common.lockfile()["poteto"]
        with (
            patch.object(
                upstream,
                "git",
                side_effect=["", "", "b" * 40, "", "R100 old new", "-old\\n+new"],
            ) as git,
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            self.assertEqual(upstream.inspect(self.home, "poteto", source), "b" * 40)
        self.assertIn("R100", out.getvalue())
        self.assertIn("+new", out.getvalue())
        commands = [c.args for c in git.call_args_list]
        self.assertTrue(
            all(
                "https://github.com/cursor/plugins.git" in args
                for args in commands
                if "fetch" in args
            )
        )

    def test_update_transaction(self):
        shutil.copytree(ROOT / "upstream", self.home / "upstream")
        lock = common.lockfile()
        src = lock["poteto"]
        files = src["files"]
        selected = "pstack/skills/bro/SKILL.md"
        before = install.snapshot(self.home / "upstream")
        original = (ROOT / "skills/bro/SKILL.md").read_bytes()

        def fixture(dir, cmd, *args, data):
            if cmd == "ls-tree":
                return b"".join(
                    b"100644 blob abc\t" + p.encode() + b"\0"
                    for p in set(files) | set(src["inventory"])
                )
            path = args[-1].split(":", 1)[1]
            if path == selected:
                return b"changed"
            return (ROOT / "upstream/poteto" / (path + ".orig")).read_bytes()

        with patch.object(upstream, "ROOT", self.home):
            with (
                patch.object(upstream, "git", side_effect=OSError),
                self.assertRaises(OSError),
            ):
                upstream.update(self.home, "poteto", lock, "c" * 40)
            self.assertEqual(before, install.snapshot(self.home / "upstream"))
            with (
                patch.object(upstream, "git", return_value=b""),
                self.assertRaises(ValueError),
            ):
                upstream.update(self.home, "poteto", lock, "c" * 40)
            self.assertEqual(before, install.snapshot(self.home / "upstream"))
            with patch.object(upstream, "git", side_effect=fixture):
                upstream.update(self.home, "poteto", lock, "c" * 40)
        self.assertEqual(files[selected]["status"], "needs-review")
        self.assertNotEqual(files[selected]["basis"], src["commit"])
        self.assertEqual((ROOT / "skills/bro/SKILL.md").read_bytes(), original)
        self.assertEqual(
            (self.home / "upstream/poteto" / (selected + ".orig")).read_bytes(),
            b"changed",
        )

    def test_tampered_marker_stops_removal(self):
        self.run_cli("--skill", "bro")
        folder = self.target / "bro"
        (folder / install.MARK).write_text("{}")
        self.run_cli("--skill", "bro", remove=True, fail=True)
        self.assertTrue((folder / "SKILL.md").exists())

    def test_official_tree_round_trip(self):
        # Exercise actual Git tree parsing and blob extraction locally without any remote.
        source = "mattpocock"
        shutil.copytree(ROOT / "upstream", self.home / "upstream")
        lock = common.lockfile()
        repo = self.home / "fixture"
        repo.mkdir()
        upstream.git(repo, "init", "-q")
        for path in lock[source]["files"]:
            dest = repo / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / "upstream" / source / (path + ".orig"), dest)
        doc = repo / "skills/productivity/grilling/SKILL.md"
        doc.write_bytes(doc.read_bytes() + b"\n## Another round\n")
        upstream.git(repo, "-c", "core.autocrlf=false", "add", "skills", "LICENSE")
        upstream.git(
            repo,
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "fixture",
        )
        new = upstream.git(repo, "rev-parse", "HEAD")
        with (
            patch.object(upstream, "ROOT", self.home),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            upstream.update(repo, source, lock, new)
        with patch.object(common, "ROOT", self.home):
            src = common.lockfile()[source]
            common.verify_source(source, src)
            self.assertEqual(src["commit"], new)
            self.assertEqual(
                src["files"]["skills/productivity/grilling/SKILL.md"]["status"],
                "needs-review",
            )
