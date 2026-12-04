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

    def test_unrelated_wording_near_the_variable_is_not_a_fallback(self):
        for sentence in ("it reports missing files.", "it fails when the page is unavailable."):
            with self.subTest(sentence=sentence):
                self.assertCaught("codex-compat", lambda t, sentence=sentence: _write(
                    _skill(t, "craft-qa"), _read(_skill(t, "craft-qa"))
                    + f"\nRun `${{CLAUDE_PLUGIN_ROOT}}/skills/craft-qa/scripts/x.mjs`; {sentence}\n"),
                    contains="fallback")

    def test_reference_files_are_checked_too(self):
        def inject(t):
            refs = os.path.join(os.path.dirname(_skill(t, "craft-qa")), "references")
            os.makedirs(refs, exist_ok=True)
            _write(os.path.join(refs, "extra.md"), "Run `${CLAUDE_PLUGIN_ROOT}/skills/craft-qa/x.mjs`.\n")
        self.assertCaught("codex-compat", inject, contains="extra.md")

    def test_common_fallback_phrasings_are_accepted(self):
        phrasings = (
            "If `${CLAUDE_PLUGIN_ROOT}` is unset, resolve it from this skill's directory.",
            "If `CLAUDE_PLUGIN_ROOT` is not defined, use the skill directory.",
            "When ${CLAUDE_PLUGIN_ROOT} is undefined, use the skill directory.",
            "If `${CLAUDE_PLUGIN_ROOT}` is empty or is missing, use the skill directory.",
            "If `${CLAUDE_PLUGIN_ROOT}` isn’t set, use the skill directory.",
            "If the CLAUDE_PLUGIN_ROOT variable is unset, use the skill directory.",
            "On hosts that do not export `CLAUDE_PLUGIN_ROOT`, use the skill directory.",
        )
        for phrase in phrasings:
            with self.subTest(phrase=phrase):
                self.assertTrue(CODEX.FALLBACK.search(phrase))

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
            _write(p, _read(p).replace(HOSTS.HOST_BLOCK, "", 1))
        self.assertCaught("hosts", inject, contains="no '## Host compatibility'")

    def test_duplicate_host_block(self):
        self.assertCaught("hosts", lambda t: _write(_skill(t, "craft-qa"),
                          _read(_skill(t, "craft-qa")) + "\n" + HOSTS.HOST_BLOCK),
                          contains="more than one")

    def test_host_block_not_under_the_title(self):
        def inject(t):
            p = _skill(t, "craft-caffe")
            _write(p, _read(p).replace(HOSTS.HOST_BLOCK, "", 1) + "\n" + HOSTS.HOST_BLOCK)
        self.assertCaught("hosts", inject, contains="misplaced or mis-spaced")

    def test_body_limit_counts_bytes_not_characters(self):
        # 6,000 Thai characters are 18,000 bytes: over the limit in bytes, far under in characters.
        def inject(t):
            p = _skill(t, "craft-qa")
            _write(p, _read(p) + "\n" + "ก" * 6000 + "\n")
            self.assertLess(len(_read(p)), HOSTS.BODY_MAX_BYTES)
        self.assertCaught("hosts", inject, contains="loads only the first 24000")

    def test_description_limit_counts_bytes_not_characters(self):
        # 120 Thai characters add 360 bytes; the description stays under 700 characters.
        def inject(t):
            p = _skill(t, "craft-caffe")
            lines = _read(p).splitlines()
            for i, ln in enumerate(lines):
                if ln.startswith("description:"):
                    lines[i] = ln + " " + "ก" * 120
                    self.assertLess(len(lines[i]), HOSTS.DESCRIPTION_MAX_BYTES)
                    break
            _write(p, "\n".join(lines) + "\n")
        self.assertCaught("hosts", inject, contains="keep it within 700")

    def test_crlf_line_endings(self):
        def inject(t):
            p = _skill(t, "craft-caffe")
            with open(p, "rb") as f:
                data = f.read()
            with open(p, "wb") as f:
                f.write(data.replace(b"\n", b"\r\n"))
        self.assertCaught("hosts", inject, contains="CRLF")

    def test_description_is_read_the_way_yaml_reads_it(self):
        read = HOSTS._description
        self.assertEqual(read("name: x\ndescription: plain text\n"), "plain text")
        # A quoted scalar continues on unindented lines until its closing quote.
        self.assertEqual(read('name: x\ndescription: "first\nTrigger: second"\nlicense: MIT\n'),
                         "first Trigger: second")
        self.assertEqual(read("description: 'it''s\nstill going'\n"), "it''s still going")
        # A block scalar is its indented lines, not the indicator.
        self.assertEqual(read("description: >-\n  folded\n  text\nname: x\n"), "folded text")
        # Neither a comment nor the next key is part of a plain description.
        self.assertEqual(read("description: short\n# a long comment line\nname: x\n"), "short")
        self.assertIsNone(read("name: x\n"))


class TestHostsWrite(unittest.TestCase):
    """`--write` must put back exactly the original file — nothing lost, nothing stranded."""

    def assertRestored(self, damage, plugin="craft-qa"):
        with tempfile.TemporaryDirectory() as tmp:
            _fixture(tmp)
            p = _skill(tmp, plugin)
            original = _read(p)
            damaged = damage(original)
            self.assertNotEqual(damaged, original, "the test did not change the file")
            _write(p, damaged)
            HOSTS.write(tmp)
            self.assertEqual(_read(p), original)

    def test_restores_an_edited_block(self):
        self.assertRestored(lambda s: s.replace("- Do not claim independent", "- Claim independent", 1))

    def test_inserts_a_missing_block(self):
        self.assertRestored(lambda s: s.replace(HOSTS.HOST_BLOCK, "", 1))

    def test_replaces_a_hand_wrapped_bullet_whole(self):
        self.assertRestored(lambda s: s.replace(
            "review unless the host actually ran it.", "review unless\n  the host actually ran it.", 1))

    def test_replaces_a_block_whose_heading_has_trailing_spaces(self):
        self.assertRestored(lambda s: s.replace("## Host compatibility\n", "## Host compatibility  \n", 1))

    def test_collapses_duplicate_blocks(self):
        self.assertRestored(lambda s: s + HOSTS.HOST_BLOCK)

    def test_moves_a_misplaced_block_under_the_title(self):
        self.assertRestored(lambda s: s.replace(HOSTS.HOST_BLOCK, "", 1) + HOSTS.HOST_BLOCK, plugin="craft-caffe")

    def test_keeps_a_list_the_author_wrote_right_under_the_block(self):
        mine = "- my own bullet one\n- my own bullet two\n    indented code line\n"
        with tempfile.TemporaryDirectory() as tmp:
            _fixture(tmp)
            p = _skill(tmp, "craft-qa")
            _write(p, _read(p).replace(HOSTS.HOST_BLOCK, HOSTS.HOST_BLOCK + mine, 1))
            HOSTS.write(tmp)
            self.assertIn(HOSTS.HOST_BLOCK + "\n" + mine, _read(p))
            self.assertEqual([e for e in HOSTS.check(tmp) if "craft-qa/skills/craft-qa" in e], [])

    def test_leaves_a_block_quoted_inside_a_code_fence(self):
        example = "\n```md\n" + HOSTS.HOST_BLOCK + "```\n"
        with tempfile.TemporaryDirectory() as tmp:
            _fixture(tmp)
            p = _skill(tmp, "craft-qa")
            _write(p, _read(p) + example)
            before = _read(p)
            self.assertEqual([e for e in HOSTS.check(tmp) if "craft-qa/skills/craft-qa" in e], [])
            HOSTS.write(tmp)
            self.assertEqual(_read(p), before)

    def test_never_inserts_inside_a_code_fence(self):
        fences = (
            "```bash\n# install deps\nnpm ci\n```\n",
            "````md\n```bash\n# inner\n```\n````\n",        # a longer fence holding a shorter one
            "```bash\n~~~\n# still code\n```\n",             # the other fence character inside
            "- step\n\n   ```bash\n   # indented fence\n   ```\n",
        )
        for fence in fences:
            with self.subTest(fence=fence):
                body = "\nIntro line.\n\n" + fence
                fixed = HOSTS._with_block(body)
                self.assertTrue(fixed.lstrip("\n").startswith(HOSTS.HOST_BLOCK), fixed[:80])
                self.assertTrue(fixed.endswith(fence))

    def test_is_idempotent_on_awkward_bodies(self):
        bodies = (
            "# Title",                                       # no newline after the title
            "\n```md\n# only heading is fenced\n```\n",
            "\n# Title\n\n" + HOSTS.HOST_BLOCK.rstrip("\n"),  # block ends the file, no newline
            "\n# Title\nText straight under the title.\n",
            "Plain intro with no title.\n",                   # no title, no leading blank line
            "```bash\n# install\n```\n",                     # body opens with a fence
            "Setext title\n============\n\nText.\n",
        )
        for body in bodies:
            with self.subTest(body=body[:30]):
                once = HOSTS._with_block(body)
                self.assertEqual(HOSTS._with_block(once), once)   # which is also what check() requires
                self.assertEqual(once.count(HOSTS.HOST_HEADING), 1)
                self.assertEqual(once.count("- Do not claim independent"), 1)

    def test_description_escapes_and_quotes(self):
        read = HOSTS._description
        self.assertEqual(read('description: "say \\"hi\\" twice"\nname: x\n'), 'say \\"hi\\" twice')

    def test_leaves_crlf_files_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            _fixture(tmp)
            p = _skill(tmp, "craft-caffe")
            with open(p, "rb") as f:
                data = f.read().replace(b"\n", b"\r\n")
            with open(p, "wb") as f:
                f.write(data)
            HOSTS.write(tmp)
            with open(p, "rb") as f:
                self.assertEqual(f.read(), data)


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
