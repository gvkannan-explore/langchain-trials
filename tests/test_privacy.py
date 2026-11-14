import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "check_privacy", Path(__file__).resolve().parents[1] / "scripts/check_privacy.py"
)
assert SPEC is not None and SPEC.loader is not None
privacy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(privacy)
SCANNER = Path(privacy.__file__).resolve()


class PrivacyTests(unittest.TestCase):
    def test_personal_paths_across_platforms_and_escaped_notebooks(self):
        for value in (
            b"/" + b"Users/person/project",
            b"/" + b"home/person/project",
            b"C:" + b"\\Users\\person\\project",
            b"C:" + b"\\\\Users\\\\person\\\\project",
        ):
            with self.subTest(value=value):
                self.assertIn("personal directory", privacy.findings(value, []))

    def test_real_email_and_known_name_are_blocked(self):
        self.assertIn("email", privacy.findings(b"person" + b"@mail.test", []))
        self.assertIn(
            "local identity",
            privacy.findings(b"A Sample Person wrote this", ["sample person"]),
        )
        self.assertFalse(privacy.findings(b"person" + b"@example.test", []))

    def test_private_files_are_blocked_even_when_force_added(self):
        for path in (
            ".env",
            ".env.local",
            "langchain-tutorial/.env",
            ".audit/evidence.md",
            "private.key",
            ".privacy-identifiers.json",
        ):
            self.assertTrue(privacy.private_path(path), path)

    def test_github_noreply_identity_is_allowed(self):
        self.assertEqual(privacy.GIT_NAME, "gvkannan-explore")
        self.assertEqual(
            privacy.GIT_EMAIL, "177444697+gvkannan-explore@users.noreply.github.com"
        )
        identities = privacy.local_identities(Path.cwd())
        self.assertNotIn(privacy.GIT_NAME.casefold(), identities)
        text = f"{privacy.GIT_NAME} <{privacy.GIT_EMAIL}>".encode()
        self.assertFalse(privacy.findings(text, identities))

    def test_env_template_and_ci_runner_are_allowed(self):
        for path in (".env.example", "runs/perform_ci.sh"):
            self.assertFalse(privacy.private_path(path), path)

    def test_staged_blob_and_history_cannot_be_hidden_by_clean_worktree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def git(*args):
                return subprocess.run(
                    ["git", *args], cwd=root, capture_output=True, check=True
                )

            git("init", "-q")
            git("config", "user.name", privacy.GIT_NAME)
            git("config", "user.email", privacy.GIT_EMAIL)
            file = root / "note.txt"
            file.write_text("/" + "Users/private-person/project")
            git("add", "note.txt")
            file.write_text("clean worktree")
            result = subprocess.run(
                ["python3", str(SCANNER), "staged"],
                cwd=root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("private-person", result.stdout + result.stderr)
            git("-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture")
            git("add", "note.txt")
            git("-c", "core.hooksPath=/dev/null", "commit", "-qm", "clean")
            result = subprocess.run(
                ["python3", str(SCANNER), "history"], cwd=root, capture_output=True
            )
            self.assertEqual(result.returncode, 1)

    def test_history_baseline_skips_only_published_commits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def git(*args, **kwargs):
                return subprocess.run(
                    ["git", *args], cwd=root, capture_output=True, check=True, **kwargs
                )

            def commit(name, email, message):
                (root / "note.txt").write_text(message)
                git("add", "note.txt")
                git(
                    "-c",
                    f"user.name={name}",
                    "-c",
                    f"user.email={email}",
                    "-c",
                    "core.hooksPath=/dev/null",
                    "commit",
                    "-qm",
                    message,
                )
                return git("rev-parse", "HEAD", text=True).stdout.strip()

            def history():
                return subprocess.run(
                    ["python3", str(SCANNER), "history"], cwd=root, capture_output=True
                ).returncode

            git("init", "-q")
            published = commit("Sample Person", "person" + "@mail.test", "published")
            commit(privacy.GIT_NAME, privacy.GIT_EMAIL, "clean")
            self.assertEqual(history(), 1)
            (root / privacy.BASELINE_FILE).write_text(f"# published\n{published}\n")
            self.assertEqual(history(), 0)
            commit("Sample Person", "person" + "@mail.test", "new work")
            self.assertEqual(history(), 1)

    def test_identity_guard_rejects_environment_overrides(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for args in (
                ("init", "-q"),
                ("config", "user.name", privacy.GIT_NAME),
                ("config", "user.email", privacy.GIT_EMAIL),
            ):
                subprocess.run(["git", *args], cwd=root, check=True)
            command = ["python3", str(SCANNER), "identity"]
            self.assertEqual(
                subprocess.run(command, cwd=root, capture_output=True).returncode, 0
            )
            result = subprocess.run(
                command,
                cwd=root,
                capture_output=True,
                env={**os.environ, "GIT_AUTHOR_NAME": "Sample Person"},
            )
            self.assertEqual(result.returncode, 1)
            self.assertNotIn(b"Sample Person", result.stdout + result.stderr)
