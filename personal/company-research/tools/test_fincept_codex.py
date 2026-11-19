"""Forwarding contract; no real model, network or credentials are used."""
import importlib.machinery
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

PATH = Path(__file__).with_name("fincept-codex")
LOADER = importlib.machinery.SourceFileLoader("fincept_codex", str(PATH))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
launcher = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(launcher)


class LauncherTests(unittest.TestCase):
    def test_native_first_run_preserves_security_and_mcp_tokens(self):
        args = ["exec", "--json", "--skip-git-repo-check", "-s", "read-only", "-c",
                'approval_policy="never"', "-c", 'mcp_servers.research_fincept.enabled=true', "-"]
        self.assertEqual(launcher.exec_arguments(args), ["exec", "-m", "gpt-6-astra", *args[1:]])

    def test_native_resume_keeps_session_and_model_placement(self):
        args = ["exec", "resume", "--json", "--skip-git-repo-check", "-c",
                'sandbox_mode="read-only"', "-c", 'approval_policy="never"', "session-id", "-"]
        self.assertEqual(launcher.exec_arguments(args), ["exec", "resume", "-m", "gpt-6-astra", *args[2:]])

    def test_explicit_models_win(self):
        for model in [["-m", "chosen"], ["--model", "chosen"], ["--model=chosen"], ["-mchosen"],
                      ["-c", 'model="chosen"'], ["--config", "model = 'chosen'"],
                      ["--config=model='chosen'"], ["-cmodel='chosen'"], ["-c", '\"model\"="chosen"']]:
            for command in [["exec"], ["exec", "resume"]]:
                args = command + ["--json"] + model + ["-"]
                with self.subTest(args=args): self.assertEqual(launcher.exec_arguments(args), args)

    def test_discovery_and_other_commands_are_identical(self):
        for args in [["--version"], ["mcp", "list", "--json"], ["mcp", "add", "example"], ["--help"], [],
                     ["login", "status"], ["-c", 'model="chosen"', "exec", "-"]]:
            with self.subTest(args=args): self.assertEqual(launcher.exec_arguments(args), args)

    def test_prompt_delimiter_and_option_values_are_not_model_options(self):
        for args in [["exec", "--", "-m"], ["exec", "-c", 'mcp_servers.model.command="example"', "-"],
                     ["exec", "--output-last-message", "-model.txt", "-"],
                     ["exec", "-c", "-m", "-"]]:
            with self.subTest(args=args): self.assertEqual(launcher.exec_arguments(args), ["exec", "-m", "gpt-6-astra", *args[1:]])

    def test_exec_preserves_environment_and_streams(self):
        with patch.object(launcher.Path, "home", return_value=Path("/fake-home")), patch.object(launcher.os, "execv") as execute:
            result = launcher.main(["exec", "--json", "-"])
        execute.assert_called_once_with("/fake-home/.local/bin/codex", ["/fake-home/.local/bin/codex", "exec", "-m", "gpt-6-astra", "--json", "-"])
        self.assertEqual(result, 0)

    def test_missing_cli_is_explicit_failure(self):
        with patch.object(launcher.Path, "home", return_value=Path("/fake-home")), patch.object(launcher.os, "execv", side_effect=FileNotFoundError("missing")), patch.object(launcher.sys, "stderr"):
            self.assertEqual(launcher.main(["--version"]), 126)

    def test_recursion_is_refused(self):
        with patch.object(launcher.Path, "resolve", return_value=Path("/same")), patch.object(launcher.os, "execv") as execute, patch.object(launcher.sys, "stderr"):
            self.assertEqual(launcher.main(["exec", "-"]), 126)
        execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
