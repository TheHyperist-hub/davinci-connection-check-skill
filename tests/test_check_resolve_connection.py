import importlib.util
import os
import sys
import types
import unittest
from pathlib import Path


SKILL_SCRIPT = (
    Path(__file__).parents[1]
    / "skills"
    / "davinci-connection-check"
    / "scripts"
    / "check_resolve_connection.py"
)


def load_checker():
    spec = importlib.util.spec_from_file_location("check_resolve_connection", SKILL_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ResolveProcessStateTests(unittest.TestCase):
    def setUp(self):
        self.checker = load_checker()

    def test_running_when_process_check_succeeds(self):
        self.checker.run_process_check = lambda command: types.SimpleNamespace(
            returncode=0, stdout="", stderr=""
        )
        self.assertEqual(self.checker.resolve_process_state(), "running")

    def test_absent_when_process_check_has_no_match(self):
        self.checker.run_process_check = lambda command: types.SimpleNamespace(
            returncode=1, stdout="", stderr=""
        )
        self.assertEqual(self.checker.resolve_process_state(), "absent")

    def test_unknown_when_process_check_is_blocked(self):
        self.checker.run_process_check = lambda command: types.SimpleNamespace(
            returncode=1, stdout="", stderr="operation not permitted"
        )
        self.assertEqual(self.checker.resolve_process_state(), "unknown")

    def test_unknown_when_process_check_times_out(self):
        self.checker.run_process_check = lambda command: None
        self.assertEqual(self.checker.resolve_process_state(), "unknown")

    def test_windows_absent_when_tasklist_reports_no_tasks(self):
        original_platform = self.checker.sys.platform
        self.checker.sys.platform = "win32"
        try:
            self.checker.run_process_check = lambda command: types.SimpleNamespace(
                returncode=0,
                stdout='INFO: No tasks are running which match the specified criteria.',
                stderr="",
            )
            self.assertEqual(self.checker.resolve_process_state(), "absent")
        finally:
            self.checker.sys.platform = original_platform


class ScriptingPathTests(unittest.TestCase):
    def test_environment_override_adds_modules_directory(self):
        checker = load_checker()
        original_env = {
            name: os.environ.get(name)
            for name in ("RESOLVE_SCRIPT_API", "RESOLVE_SCRIPT_LIB")
        }
        original_path = sys.path[:]
        try:
            os.environ["RESOLVE_SCRIPT_API"] = "/custom/resolve/Scripting"
            os.environ["RESOLVE_SCRIPT_LIB"] = "/custom/resolve/fusionscript.so"
            script_api, script_lib = checker.configure_scripting_paths()
            self.assertEqual(script_api, "/custom/resolve/Scripting")
            self.assertEqual(script_lib, "/custom/resolve/fusionscript.so")
            self.assertEqual(
                os.environ["RESOLVE_SCRIPT_API"], "/custom/resolve/Scripting"
            )
            self.assertIn("/custom/resolve/Scripting/Modules", sys.path)
        finally:
            for name, value in original_env.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value
            sys.path[:] = original_path


if __name__ == "__main__":
    unittest.main()
