"""Test the restricted Molecule entry point without starting containers."""

import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
MAIN = "import runpy, sys; sys.exit(runpy.run_path('runtests')['main']())"


class TestCiEntrypoint(unittest.TestCase):
    def run_entrypoint(self, *arguments, status=0):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            command = path / "molecule"
            command.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\nexit "$STATUS"\n')
            command.chmod(0o755)
            result = subprocess.run(
                [sys.executable, "-c", MAIN, *arguments],
                cwd=ROOT,
                env={
                    **os.environ,
                    "HOME": str(path),
                    "PATH": f"{path}:{os.environ['PATH']}",
                    "STATUS": str(status),
                },
                capture_output=True,
                text=True,
            )
        return result

    def test_runs_default_scenario(self):
        result = self.run_entrypoint()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["test"])

    def test_forwards_allowlisted_scenario(self):
        result = self.run_entrypoint("--scenario-name=local")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["test", "--scenario-name=local"])

    def test_rejects_unsupported_arguments(self):
        for argument in ("--driver-name=other", "--all", "--", "-e", "../other"):
            with self.subTest(argument=argument):
                result = self.run_entrypoint(argument)
                self.assertEqual(result.returncode, 2)
                self.assertIn("unsupported", result.stderr.lower())
                self.assertEqual(result.stdout, "")

    def test_returns_molecule_status(self):
        result = self.run_entrypoint(status=17)
        self.assertEqual(result.returncode, 17)

    def test_dangling_user_role_link_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            roles = root / ".ansible" / "roles"
            roles.mkdir(parents=True)
            link = roles / "openwisp.openwisp2"
            link.symlink_to(root / "deleted-checkout")
            fake = root / "molecule"
            fake.write_text(
                "#!/bin/sh\nrole=${ANSIBLE_ROLES_PATH%%:*}\n"
                '[ -L "$role/openwisp.openwisp2" ] || exit 19\n'
            )
            fake.chmod(0o755)
            result = subprocess.run(
                [sys.executable, "-c", MAIN],
                cwd=ROOT,
                env={
                    **os.environ,
                    "HOME": str(root),
                    "TMPDIR": str(root),
                    "PATH": f"{root}:{os.environ['PATH']}",
                },
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(os.readlink(link), str(root / "deleted-checkout"))

    def test_full_entrypoint_runs_ci_tests(self):
        for arguments in ([], ["--scenario-name=default"], ["--scenario-name=local"]):
            with self.subTest(arguments=arguments):
                with patch.object(sys, "argv", ["runtests", *arguments]):
                    with patch("subprocess.run") as run:
                        run.return_value.returncode = 0
                        with patch("subprocess.call", return_value=0) as call:
                            with self.assertRaises(SystemExit) as result:
                                runpy.run_path("runtests", run_name="__main__")
                self.assertEqual(result.exception.code, 0)
                run.assert_called_once_with(
                    [
                        sys.executable,
                        "-m",
                        "unittest",
                        "discover",
                        "-s",
                        "tests",
                        "-p",
                        "test_ci_*.py",
                    ]
                )
                self.assertEqual(
                    call.call_args.args[0], ["molecule", "test", *arguments]
                )
                call.assert_called_once()

    def test_focused_ci_tests_do_not_run_molecule(self):
        with patch.object(sys, "argv", ["runtests", "--ci-tests"]):
            with patch("subprocess.run") as run:
                run.return_value.returncode = 0
                with patch("subprocess.call") as call:
                    with self.assertRaises(SystemExit) as result:
                        runpy.run_path("runtests", run_name="__main__")
        self.assertEqual(result.exception.code, 0)
        run.assert_called_once()
        call.assert_not_called()

    def test_failing_ci_tests_stop_molecule(self):
        with patch.object(sys, "argv", ["runtests"]):
            with patch("subprocess.run") as run:
                run.return_value.returncode = 1
                with patch("subprocess.call") as call:
                    with self.assertRaises(SystemExit) as result:
                        runpy.run_path("runtests", run_name="__main__")
        self.assertEqual(result.exception.code, 1)
        call.assert_not_called()
