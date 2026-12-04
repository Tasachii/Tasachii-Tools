#!/usr/bin/env python3
"""Fault-injection self-test for every marketplace guard.

A guard is only worth trusting if it fails when it should. For each class of drift this repo can
suffer, this suite copies the repo's inputs into a temp dir, injects exactly that fault, and asserts
the matching guard catches it — and, first, that all guards pass on the untouched repo. Pure stdlib
`unittest`, no third-party runner, matching the repo's dependency-free house style.

Run:  python3 -m unittest discover -s tests   (or)   python3 tests/test_guards.py
"""
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = os.path.join(ROOT, "scripts")


def _load(fname):
    spec = importlib.util.spec_from_file_location(fname.replace("-", "_")[:-3], os.path.join(SCRIPTS, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


VERSIONS = _load("check-versions.py")
PLUGINS = _load("check-plugins.py")
SCHEMA = _load("check-schema.py")
REFERENCES = _load("check-references.py")
LINKS = _load("check-links.py")
TRIGGERS = _load("check-triggers.py")
CODEX = _load("check-codex-compat.py")
HOSTS = _load("check-hosts.py")
SHELL = _load("check-shell.py")

with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json")) as _f:
    MARKETPLACE_VERSION = json.load(_f)["metadata"]["version"]

GUARDS = {
    "versions": VERSIONS,
    "plugins": PLUGINS,
    "schema": SCHEMA,
    "references": REFERENCES,
    "links": LINKS,
    "triggers": TRIGGERS,
    "codex-compat": CODEX,
    "hosts": HOSTS,
    "shell": SHELL,
}


def _version(plugin):
    """The plugin's current version, so fault injections survive every version bump."""
    with open(os.path.join(ROOT, "plugins", plugin, ".claude-plugin", "plugin.json")) as f:
        return json.load(f)["version"]


def _row(plugin, version=None):
    """The start of a plugin's row in the README '## Plugins' table."""
    return f"| `{plugin}` | {version or _version(plugin)} |"


# ---- small file helpers -------------------------------------------------------------------------


def _read(path):
    with open(path) as f:
        return f.read()


def _write(path, text):
    with open(path, "w") as f:
        f.write(text)


def _edit(path, old, new):
    _write(path, _read(path).replace(old, new, 1))


def _edit_json(path, mutate):
    with open(path) as f:
        obj = json.load(f)
    mutate(obj)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)


def _fixture(tmp):
    """Copy the inputs the guards read into a temp repo root."""
    for d in (".claude-plugin", ".agents", "plugins", "scripts", "docs"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(tmp, d))
    for f in ("README.md", "CHANGELOG.md", "CONTRIBUTING.md"):
        shutil.copy(os.path.join(ROOT, f), os.path.join(tmp, f))


def _skill(tmp, plugin, skill="__same__"):
    skill = plugin if skill == "__same__" else skill
    return os.path.join(tmp, "plugins", plugin, "skills", skill, "SKILL.md")


def _plugin_json(tmp, plugin):
    return os.path.join(tmp, "plugins", plugin, ".claude-plugin", "plugin.json")


# ---- baseline: everything green on the real repo and on a fresh fixture --------------------------


class TestBaseline(unittest.TestCase):
    def test_real_repo_is_green(self):
        for label, mod in GUARDS.items():
            with self.subTest(guard=label):
                self.assertEqual(mod.check(ROOT), [], f"{label} should pass on the real repo")

    def test_fresh_fixture_is_green(self):
        with tempfile.TemporaryDirectory() as tmp:
            _fixture(tmp)
            for label, mod in GUARDS.items():
                with self.subTest(guard=label):
                    self.assertEqual(mod.check(tmp), [], f"{label} should pass on an untouched fixture")


# ---- fault injection ----------------------------------------------------------------------------


class FaultCase(unittest.TestCase):
    """Base: run `inject(tmp)`, assert `guard` catches it (and optionally that a message matches)."""

    def assertCaught(self, guard, inject, contains=None):
        with tempfile.TemporaryDirectory() as tmp:
            _fixture(tmp)
            inject(tmp)
            errors = GUARDS[guard].check(tmp)
            self.assertTrue(errors, f"{guard} did not catch the injected fault")
            if contains:
                self.assertTrue(
                    any(contains in e for e in errors),
                    f"{guard} caught something, but no message contained {contains!r}: {errors}",
                )


class TestVersionDiscipline(FaultCase):
    def test_plugin_readme_drift(self):
        self.assertCaught("versions", lambda t: _edit(os.path.join(t, "README.md"),
                          _row("craft-caffe"), _row("craft-caffe", "9.9.9")))

    def test_marketplace_version_not_semver(self):
        self.assertCaught("versions", lambda t: _edit_json(
            os.path.join(t, ".claude-plugin/marketplace.json"),
            lambda o: o["metadata"].__setitem__("version", "0.9")))

    def test_marketplace_bumped_without_changelog(self):
        self.assertCaught("versions", lambda t: _edit_json(
            os.path.join(t, ".claude-plugin/marketplace.json"),
            lambda o: o["metadata"].__setitem__("version", "9.9.9")),
            contains="CHANGELOG newest entry")

    def test_changelog_ahead_of_manifest(self):
        cur = f"## {MARKETPLACE_VERSION} —"
        self.assertCaught("versions", lambda t: _edit(os.path.join(t, "CHANGELOG.md"),
                          cur, f"## 9.9.9 — 2026-07-18\n\n### Changed\n- ghost\n\n{cur}"),
                          contains="CHANGELOG newest entry")

    def test_stale_readme_version_mention(self):
        self.assertCaught("versions", lambda t: _edit(os.path.join(t, "README.md"),
                          f"currently `{MARKETPLACE_VERSION}`", "currently `0.1.0`"), contains="currently")

    def test_plugin_name_set_mismatch(self):
        self.assertCaught("versions", lambda t: _edit(os.path.join(t, "README.md"),
                          _row("craft-slides"),
                          "| `craft-ghost` | 1.0.0 | ghost |\n" + _row("craft-slides")),
                          contains="plugin-name mismatch")

    def test_install_guide_cannot_omit_a_marketplace_plugin(self):
        def inject(t):
            guide = os.path.join(t, ".claude-plugin/README.md")
            _edit(guide, "/plugin install craft-stack@tasachii-tools\n", "")
            lines = [line for line in _read(guide).splitlines() if not line.startswith("| `craft-stack` |")]
            _write(guide, "\n".join(lines) + "\n")

        self.assertCaught("versions", inject, contains="install guide")

    def test_changelog_out_of_order(self):
        self.assertCaught("versions", lambda t: _edit(os.path.join(t, "CHANGELOG.md"),
                          "## 0.8.0 —", "## 0.9.9 —"), contains="strictly below")

    def test_plugin_bump_not_recorded_in_changelog(self):
        def inject(t):
            _edit_json(_plugin_json(t, "craft-caffe"), lambda o: o.__setitem__("version", "0.2.7"))
            _edit(os.path.join(t, "README.md"), _row("craft-caffe"), _row("craft-caffe", "0.2.7"))
        self.assertCaught("versions", inject, contains="never records")

    def test_plugin_cannot_borrow_another_plugins_changelog_version(self):
        def inject(t):
            _edit_json(_plugin_json(t, "craft-data"), lambda o: o.__setitem__("version", "0.2.0"))
            _edit(os.path.join(t, "README.md"), _row("craft-data"), _row("craft-data", "0.2.0"))

        # 0.2.0 already exists for craft-caffe; craft-data still needs its own record.
        self.assertCaught("versions", inject, contains="craft-data at its current version 0.2.0")

    def test_plugin_cannot_borrow_version_from_same_multi_plugin_line(self):
        def inject(t):
            _edit_json(_plugin_json(t, "craft-readme"), lambda o: o.__setitem__("version", "0.2.0"))
            _edit(os.path.join(t, "README.md"), _row("craft-readme"), _row("craft-readme", "0.2.0"))

        # The catalog changelog line contains craft-readme 0.4.0 and then craft-caffe 0.2.0.
        # The latter version belongs only to craft-caffe, despite sharing the same physical line.
        self.assertCaught("versions", inject, contains="craft-readme at its current version 0.2.0")


class TestSchema(FaultCase):
    def test_plugin_json_missing_version(self):
        self.assertCaught("schema", lambda t: _edit_json(_plugin_json(t, "craft-caffe"),
                          lambda o: o.pop("version", None)))

    def test_skill_frontmatter_name_mismatch(self):
        self.assertCaught("schema", lambda t: _edit(_skill(t, "craft-caffe"),
                          "name: craft-caffe", "name: wrongname"),
                          contains="does not match its directory")

    def test_skill_without_triggers(self):
        def inject(t):
            d = os.path.join(t, "plugins", "craft-caffe", "skills", "faketest")
            os.makedirs(d)
            _write(os.path.join(d, "SKILL.md"),
                   "---\nname: faketest\ndescription: It just does some things quietly.\n---\n\nNothing here.\n")
        self.assertCaught("schema", inject, contains="no triggers")


class TestReferences(FaultCase):
    def test_missing_skill_reference(self):
        self.assertCaught("references", lambda t: _write(_skill(t, "craft-qa"),
                          _read(_skill(t, "craft-qa")) + "\nSee `references/ghost.md` for details.\n"),
                          contains="ghost.md")

    def test_bare_runnable_script_path(self):
        def inject(t):
            open(os.path.join(t, "plugins/craft-slides/skills/craft-slides/scripts/exists.mjs"), "w").close()
            _write(_skill(t, "craft-slides"),
                   _read(_skill(t, "craft-slides")) + "\n```bash\nnode scripts/exists.mjs deck.html\n```\n")
        self.assertCaught("references", inject, contains="cwd")

    def test_missing_plugin_root_reference(self):
        self.assertCaught("references", lambda t: _write(_skill(t, "craft-qa"),
                          _read(_skill(t, "craft-qa")) + "\nRun `${CLAUDE_PLUGIN_ROOT}/nope/missing.mjs`.\n"),
                          contains="nope/missing.mjs")


class TestLinks(FaultCase):
    def test_broken_relative_link(self):
        self.assertCaught("links", lambda t: _write(os.path.join(t, "EXTRA.md"),
                          "# Extra\n\nSee [the thing](does-not-exist.md).\n"), contains="does-not-exist.md")

    def test_broken_anchor(self):
        self.assertCaught("links", lambda t: _write(os.path.join(t, "EXTRA.md"),
                          "# Extra\n\nJump to [nowhere](README.md#no-such-heading).\n"),
                          contains="no-such-heading")


class TestCodexCompat(FaultCase):
    def test_plugin_root_without_fallback(self):
        # A ${CLAUDE_PLUGIN_ROOT} reference with no "if unset" fallback breaks on Codex.
        self.assertCaught("codex-compat", lambda t: _write(_skill(t, "craft-qa"),
                          _read(_skill(t, "craft-qa"))
                          + "\nRun `${CLAUDE_PLUGIN_ROOT}/skills/craft-qa/scripts/x.mjs`.\n"),
                          contains="fallback")

    def test_plugin_root_with_fallback_is_allowed(self):
        # The same reference passes once it spells out the unset-variable fallback.
        with tempfile.TemporaryDirectory() as tmp:
            _fixture(tmp)
            _write(_skill(tmp, "craft-qa"), _read(_skill(tmp, "craft-qa")) + (
                "\nRun `${CLAUDE_PLUGIN_ROOT}/skills/craft-qa/scripts/x.mjs`. If "
                "`${CLAUDE_PLUGIN_ROOT}` is unset, resolve it relative to this skill's own "
                "directory.\n"))
            self.assertEqual(CODEX.check(tmp), [], "a documented fallback must satisfy the guard")


class TestHosts(FaultCase):
    def test_edited_host_block(self):
        self.assertCaught("hosts", lambda t: _edit(_skill(t, "craft-qa"),
                          "- Do not claim independent or subagent review", "- Claim whatever review"),
                          contains="host block differs")

    def test_missing_host_block(self):
        def inject(t):
            p = _skill(t, "craft-caffe")
            _write(p, HOSTS.BLOCK.sub("", _read(p), count=1))
        self.assertCaught("hosts", inject, contains="no '## Host compatibility'")

    def test_body_longer_than_antigravity_loads(self):
        self.assertCaught("hosts", lambda t: _write(_skill(t, "craft-qa"),
                          _read(_skill(t, "craft-qa")) + "\n" + "filler line\n" * 2200),
                          contains="loads only the first 24000")

    def test_description_longer_than_the_listing_margin(self):
        def inject(t):
            p = _skill(t, "craft-caffe")
            lines = _read(p).splitlines()
            for i, ln in enumerate(lines):
                if ln.startswith("description:"):
                    lines[i] = ln + " padding" * 40
                    break
            _write(p, "\n".join(lines) + "\n")
        self.assertCaught("hosts", inject, contains="keep it within 700")

    def test_write_restores_an_edited_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            _fixture(tmp)
            p = _skill(tmp, "craft-qa")
            _edit(p, "- Do not claim independent or subagent review", "- Claim whatever review")
            self.assertIn("plugins/craft-qa/skills/craft-qa/SKILL.md", HOSTS.write(tmp))
            self.assertEqual([e for e in HOSTS.check(tmp) if "craft-qa/skills/craft-qa" in e], [])


class TestShell(FaultCase):
    @unittest.skipUnless(shutil.which("shellcheck"), "shellcheck not installed")
    def test_bad_repo_script(self):
        # A real script with cd-without-exit must fail the full-severity pass.
        self.assertCaught("shell", lambda t: _write(os.path.join(t, "scripts", "bad.sh"),
                          "#!/bin/bash\ncd /nowhere\nrm -rf ./*\n"), contains="bad.sh")

    @unittest.skipUnless(shutil.which("shellcheck"), "shellcheck not installed")
    def test_bad_skill_snippet(self):
        # A SKILL.md bash fence is checked at warning severity (style notes stay allowed).
        self.assertCaught("shell", lambda t: _write(_skill(t, "craft-caffe"),
                          _read(_skill(t, "craft-caffe")) + "\n```bash\ncd /tmp\n```\n"),
                          contains="bash fence")


class TestTriggers(FaultCase):
    def test_cross_skill_collision(self):
        def inject(t):
            for plugin in ("craft-caffe", "craft-qa"):
                p = _skill(t, plugin)
                lines = _read(p).splitlines()
                for i, ln in enumerate(lines):
                    if ln.startswith("description:"):
                        lines[i] = ln + " 'zzcollide'"
                        break
                _write(p, "\n".join(lines) + "\n")
        self.assertCaught("triggers", inject, contains="zzcollide")


# ---- the shipped Node checker's own argument guard ----------------------------------------------


class TestScreenshotCheck(unittest.TestCase):
    SCRIPT = os.path.join(ROOT, "plugins/craft-slides/skills/craft-slides/scripts/screenshot-check.mjs")

    @unittest.skipIf(shutil.which("node") is None, "node not installed")
    def test_usage_guard_exits_2(self):
        r = subprocess.run(["node", self.SCRIPT], capture_output=True, text=True, timeout=30, check=False)
        self.assertEqual(r.returncode, 2, f"expected exit 2 on missing arg, got {r.returncode}: {r.stderr}")
        self.assertIn("usage", (r.stderr + r.stdout).lower())


if __name__ == "__main__":
    unittest.main()
