"""Behavior tests for scripts/install.sh using isolated Claude/Codex/Antigravity CLI stubs."""

import json
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
INSTALLER = ROOT / "scripts" / "install.sh"

STUB = r'''#!/usr/bin/env python3
import json
import os
import sys

host = os.path.basename(sys.argv[0])
args = sys.argv[1:]
with open(os.environ["STUB_LOG"], "a", encoding="utf-8") as stream:
    stream.write(json.dumps([host, *args]) + "\n")

if os.environ.get("STUB_LIST_TARGET") and args[:2] == ["plugin", "install"] and os.path.isdir(args[-1]):
    with open(os.environ["STUB_LIST_TARGET"], "w", encoding="utf-8") as stream:
        json.dump(sorted(os.listdir(args[-1])), stream)

fail_match = os.environ.get("STUB_FAIL_MATCH", "")
if fail_match and fail_match in " ".join(args):
    print(os.environ.get("STUB_ERROR", "stub failure"), file=sys.stderr)
    raise SystemExit(int(os.environ.get("STUB_EXIT", "7")))

marketplaces = [value for value in os.environ.get("STUB_MARKETPLACES", "").split(",") if value]
installed = [value for value in os.environ.get("STUB_INSTALLED", "").split(",") if value]
if args == ["plugin", "marketplace", "list", "--json"]:
    if host == "claude":
        print(json.dumps([{"name": name} for name in marketplaces]))
    else:
        print(json.dumps({"marketplaces": [{"name": name} for name in marketplaces]}))
elif args == ["plugin", "list", "--json"]:
    if host == "agy":
        rows = [value.partition("@") for value in installed]
        print(json.dumps([{"name": name, "version": version} for name, _, version in rows]))
    elif host == "claude":
        print(json.dumps([{os.environ.get("STUB_ROW_KEY", "id"): plugin_id} for plugin_id in installed]))
    else:
        print(json.dumps({"installed": [{"pluginId": plugin_id} for plugin_id in installed]}))
'''


class InstallerCase(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.temp = Path(self.tempdir.name)
        self.repo = self.temp / "repo with spaces"
        (self.repo / "scripts").mkdir(parents=True)
        (self.repo / ".claude-plugin").mkdir()
        (self.repo / "plugins" / "not-in-catalog").mkdir(parents=True)
        shutil.copy2(INSTALLER, self.repo / "scripts" / "install.sh")
        manifest = {
            "name": "tasachii-tools",
            "plugins": [
                {"name": "alpha", "source": "./plugins/alpha"},
                {"name": "beta", "source": "./plugins/beta"},
            ],
        }
        (self.repo / ".claude-plugin" / "marketplace.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )

        self.bin = self.temp / "bin"
        self.bin.mkdir()
        for command in ("bash", "dirname", "python3", "sed"):
            target = shutil.which(command)
            if target is None:
                self.fail(f"test prerequisite is missing: {command}")
            (self.bin / command).symlink_to(target)
        self.log = self.temp / "calls.jsonl"
        self.env = {
            **os.environ,
            "PATH": str(self.bin),
            "STUB_LOG": str(self.log),
            "STUB_MARKETPLACES": "",
            "STUB_INSTALLED": "",
        }

    def tearDown(self):
        self.tempdir.cleanup()

    def add_host(self, host):
        path = self.bin / host
        path.write_text(STUB, encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IXUSR)

    def run_installer(self, *args, **env):
        return subprocess.run(
            ["bash", str(self.repo / "scripts" / "install.sh"), *args],
            cwd=self.repo,
            env={**self.env, **env},
            capture_output=True,
            text=True,
            check=False,
        )

    def calls(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def test_missing_option_values_are_usage_errors(self):
        for option in ("--tool", "--source"):
            for args in ((option,), (option, "--local")):
                with self.subTest(args=args):
                    result = self.run_installer(*args)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(f"{option} requires a value", result.stderr)
                    self.assertNotIn("shift", result.stderr)

    def test_invalid_tool_is_rejected_before_any_cli_call(self):
        self.add_host("claude")
        result = self.run_installer("--tool", "other")
        self.assertEqual(result.returncode, 2)
        self.assertIn("auto|claude|codex|antigravity|both|all", result.stderr)
        self.assertEqual(self.calls(), [])

    def test_explicit_missing_binary_fails(self):
        result = self.run_installer("--tool", "codex")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("'codex' was selected but was not found", result.stderr)

    def test_both_preflights_binaries_before_changing_either_host(self):
        self.add_host("claude")
        result = self.run_installer("--tool", "both")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("'codex' was selected but was not found", result.stderr)
        self.assertEqual(self.calls(), [])

    def test_claude_uses_install_and_preserves_source_as_one_argument(self):
        self.add_host("claude")
        source = "/tmp/marketplace source with spaces"
        result = self.run_installer("--tool", "claude", "--source", source)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(),
            [
                ["claude", "plugin", "marketplace", "list", "--json"],
                ["claude", "plugin", "marketplace", "add", source],
                ["claude", "plugin", "list", "--json"],
                ["claude", "plugin", "install", "alpha@tasachii-tools"],
                ["claude", "plugin", "install", "beta@tasachii-tools"],
            ],
        )
        self.assertNotIn("not-in-catalog", result.stdout)

    def test_codex_uses_add_and_local_path_is_one_argument(self):
        self.add_host("codex")
        result = self.run_installer("--tool", "codex", "--local")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(),
            [
                ["codex", "plugin", "marketplace", "list", "--json"],
                ["codex", "plugin", "marketplace", "add", str(self.repo)],
                ["codex", "plugin", "list", "--json"],
                ["codex", "plugin", "add", "alpha@tasachii-tools"],
                ["codex", "plugin", "add", "beta@tasachii-tools"],
            ],
        )

    def test_repeat_skips_only_entries_confirmed_by_cli_status(self):
        self.add_host("codex")
        result = self.run_installer(
            "--tool",
            "codex",
            STUB_MARKETPLACES="tasachii-tools",
            STUB_INSTALLED="alpha@tasachii-tools,beta@tasachii-tools",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(),
            [
                ["codex", "plugin", "marketplace", "list", "--json"],
                ["codex", "plugin", "list", "--json"],
            ],
        )
        self.assertIn("marketplace tasachii-tools is already configured", result.stdout)
        self.assertIn("alpha@tasachii-tools is already installed", result.stdout)

    def test_marketplace_add_failure_is_not_reported_as_already_added(self):
        self.add_host("claude")
        result = self.run_installer(
            "--tool",
            "claude",
            STUB_FAIL_MATCH="marketplace add",
            STUB_ERROR="network unavailable",
        )
        self.assertEqual(result.returncode, 7)
        self.assertIn("network unavailable", result.stderr)
        self.assertNotIn("already", result.stdout)
        self.assertEqual(len(self.calls()), 2)

    def test_plugin_failure_propagates_and_stops_the_install(self):
        self.add_host("codex")
        result = self.run_installer(
            "--tool",
            "codex",
            STUB_MARKETPLACES="tasachii-tools",
            STUB_FAIL_MATCH="plugin add alpha@tasachii-tools",
            STUB_ERROR="permission denied",
        )
        self.assertEqual(result.returncode, 7)
        self.assertIn("permission denied", result.stderr)
        self.assertNotIn(["codex", "plugin", "add", "beta@tasachii-tools"], self.calls())

    def test_status_query_failure_propagates(self):
        self.add_host("claude")
        result = self.run_installer(
            "--tool",
            "claude",
            STUB_FAIL_MATCH="marketplace list --json",
            STUB_ERROR="configuration unreadable",
        )
        self.assertEqual(result.returncode, 7)
        self.assertIn("configuration unreadable", result.stderr)
        self.assertEqual(len(self.calls()), 1)

    def test_auto_fails_when_neither_host_exists(self):
        result = self.run_installer()
        self.assertEqual(result.returncode, 1)
        self.assertIn("none of 'claude', 'codex', or 'agy'", result.stderr)

    def add_catalog_version(self, name, version):
        directory = self.repo / "plugins" / name / ".claude-plugin"
        directory.mkdir(parents=True)
        (directory / "plugin.json").write_text(json.dumps({"name": name, "version": version}), encoding="utf-8")

    def test_antigravity_local_installs_each_plugin_directory_as_one_argument(self):
        self.add_host("agy")
        self.add_catalog_version("alpha", "1.0.0")
        self.add_catalog_version("beta", "1.0.0")
        result = self.run_installer("--tool", "antigravity", "--local", STUB_INSTALLED="alpha@1.0.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        # A checkout is always reinstalled, even at an unchanged version.
        self.assertEqual(
            self.calls(),
            [
                ["agy", "plugin", "list", "--json"],
                ["agy", "plugin", "install", str(self.repo / "plugins" / "alpha")],
                ["agy", "plugin", "install", str(self.repo / "plugins" / "beta")],
            ],
        )

    def test_antigravity_github_source_uses_folder_urls_and_skips_current_versions(self):
        self.add_host("agy")
        self.add_catalog_version("alpha", "1.0.0")
        self.add_catalog_version("beta", "2.0.0")
        result = self.run_installer(
            "--tool", "antigravity", "--source", "owner/repo", STUB_INSTALLED="alpha@1.0.0,beta@1.9.0"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.calls(),
            [
                ["agy", "plugin", "list", "--json"],
                ["agy", "plugin", "install", "https://github.com/owner/repo/tree/main/plugins/beta"],
            ],
        )
        self.assertIn("alpha 1.0.0 is already installed", result.stdout)

    def test_antigravity_rejects_an_unusable_source_before_any_cli_call(self):
        self.add_host("agy")
        for source in (
            "https://github.com/owner/repo.git",
            "owner/repo/extra",
            "just-a-word",
            "owner/repo.git",
            "owner/repo#dev",
            "owner/*",
            "owner/..",
            "owner/.",
            "a-/b",
            "~me/repo",
            str(self.temp),  # an existing directory that holds no plugins
        ):
            with self.subTest(source=source):
                result = self.run_installer("--tool", "antigravity", "--source", source)
                self.assertEqual(result.returncode, 2)
                self.assertIn("Antigravity needs --source owner/repo", result.stderr)
        self.assertEqual(self.calls(), [])

    def test_antigravity_checkout_missing_a_plugin_folder_is_rejected_up_front(self):
        self.add_host("agy")
        self.add_catalog_version("alpha", "1.0.0")  # the catalog also lists beta
        result = self.run_installer("--tool", "antigravity", "--local")
        self.assertEqual(result.returncode, 2)
        self.assertIn("holding the plugin folders", result.stderr)
        self.assertEqual(self.calls(), [])

    def test_a_relative_owner_repo_is_never_mistaken_for_a_local_folder(self):
        self.add_host("agy")
        (self.repo / "owner" / "repo").mkdir(parents=True)  # same spelling exists under the cwd
        result = self.run_installer("--tool", "antigravity", "--source", "owner/repo")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            ["agy", "plugin", "install", "https://github.com/owner/repo/tree/main/plugins/alpha"], self.calls()
        )

    def test_all_rejects_a_bad_antigravity_source_before_changing_any_host(self):
        for host in ("claude", "codex", "agy"):
            self.add_host(host)
        result = self.run_installer("--tool", "all", "--source", "https://github.com/owner/repo.git")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Antigravity needs --source owner/repo", result.stderr)
        self.assertEqual(self.calls(), [])

    def test_antigravity_install_failure_propagates_and_stops(self):
        self.add_host("agy")
        self.add_catalog_version("alpha", "1.0.0")
        self.add_catalog_version("beta", "1.0.0")
        result = self.run_installer(
            "--tool", "antigravity", "--local", STUB_FAIL_MATCH="plugins/alpha", STUB_ERROR="copy failed"
        )
        self.assertEqual(result.returncode, 7)
        self.assertIn("copy failed", result.stderr)
        self.assertEqual(len(self.calls()), 2)

    def add_bundle(self, version="3.0.0"):
        """Give the fixture catalog a bundle entry at the repository root."""
        path = self.repo / ".claude-plugin" / "marketplace.json"
        catalog = json.loads(path.read_text(encoding="utf-8"))
        catalog["plugins"].insert(0, {"name": "everything", "source": "./"})
        path.write_text(json.dumps(catalog), encoding="utf-8")
        (self.repo / "plugin.json").write_text(json.dumps({"name": "everything", "version": version}))

    def test_a_catalog_with_a_bundle_installs_only_the_bundle(self):
        self.add_bundle()
        self.add_host("claude")
        result = self.run_installer("--tool", "claude")
        self.assertEqual(result.returncode, 0, result.stderr)
        installs = [call for call in self.calls() if call[1:3] == ["plugin", "install"]]
        self.assertEqual(installs, [["claude", "plugin", "install", "everything@tasachii-tools"]])

    def test_a_host_that_has_single_plugins_keeps_them_and_skips_the_bundle(self):
        self.add_bundle()
        for host, installed in (("claude", "alpha@tasachii-tools"), ("codex", "beta@tasachii-tools"), ("agy", "alpha@1.0.0")):
            with self.subTest(host=host):
                if self.log.exists():
                    self.log.unlink()
                self.add_host(host)
                tool = "antigravity" if host == "agy" else host
                result = self.run_installer(
                    "--tool", tool, "--local", STUB_MARKETPLACES="tasachii-tools", STUB_INSTALLED=installed
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("single plugins are already installed", result.stdout)
                self.assertFalse(
                    [call for call in self.calls() if call[1:3] in (["plugin", "install"], ["plugin", "add"])]
                )

    def test_antigravity_installs_the_bundle_from_the_repository_root(self):
        self.add_bundle()
        self.add_host("agy")
        result = self.run_installer("--tool", "antigravity", "--local")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls()[-1], ["agy", "plugin", "install", str(self.repo)])
        self.assertIn("is not a Git checkout", result.stdout)

        self.log.unlink()
        result = self.run_installer("--tool", "antigravity", "--source", "owner/repo")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls()[-1], ["agy", "plugin", "install", "https://github.com/owner/repo"])

        self.log.unlink()
        result = self.run_installer(
            "--tool", "antigravity", "--source", "owner/repo", STUB_INSTALLED="everything@3.0.0"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [["agy", "plugin", "list", "--json"]])
        self.assertIn("everything 3.0.0 is already installed", result.stdout)

    @unittest.skipUnless(shutil.which("git"), "git not installed")
    def test_a_git_checkout_reaches_antigravity_as_a_clean_copy(self):
        self.add_bundle()
        self.add_host("agy")
        for command in ("git", "rm"):
            (self.bin / command).symlink_to(shutil.which(command))
        (self.repo / ".gitignore").write_text("ignored/\n", encoding="utf-8")
        (self.repo / "ignored").mkdir()
        (self.repo / "ignored" / "big.bin").write_text("x", encoding="utf-8")
        (self.repo / "untracked.md").write_text("new work", encoding="utf-8")
        git = ["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run([*git, "init", "-q"], check=True)
        subprocess.run([*git, "add", "plugin.json", ".gitignore"], check=True)
        subprocess.run([*git, "commit", "-q", "-m", "init"], check=True)

        listing = self.temp / "listing.json"
        result = self.run_installer("--tool", "antigravity", "--local", STUB_LIST_TARGET=str(listing))
        self.assertEqual(result.returncode, 0, result.stderr)
        target = self.calls()[-1][-1]
        self.assertNotEqual(target, str(self.repo))
        seen = json.loads(listing.read_text(encoding="utf-8"))
        self.assertIn("plugin.json", seen)
        self.assertIn("untracked.md", seen)      # unpublished work still installs
        self.assertNotIn("ignored", seen)
        self.assertNotIn(".git", seen)
        self.assertFalse(os.path.exists(target), "the staged copy is removed afterwards")

    def test_a_checkout_without_the_bundle_manifest_is_rejected_up_front(self):
        self.add_bundle()
        (self.repo / "plugin.json").unlink()
        self.add_host("agy")
        result = self.run_installer("--tool", "antigravity", "--local")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(self.calls(), [])

    def test_a_listing_row_without_the_expected_key_is_an_error(self):
        self.add_host("claude")
        result = self.run_installer("--tool", "claude", STUB_INSTALLED="alpha@tasachii-tools", STUB_ROW_KEY="other")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("JSON row without", result.stderr)

    def test_all_preflights_every_binary_before_changing_any_host(self):
        self.add_host("claude")
        self.add_host("codex")
        result = self.run_installer("--tool", "all")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("'agy' was selected but was not found", result.stderr)
        self.assertEqual(self.calls(), [])

    def test_auto_skips_antigravity_when_the_source_only_suits_marketplaces(self):
        self.add_host("claude")
        self.add_host("agy")
        result = self.run_installer("--source", "https://github.com/owner/repo.git")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("agy: skipped", result.stdout)
        self.assertNotIn("agy", [call[0] for call in self.calls()])


if __name__ == "__main__":
    unittest.main()
