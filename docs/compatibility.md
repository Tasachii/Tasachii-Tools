# Platform compatibility

Tasachii-Tools ships one `skills/` tree per plugin. Each host reads that tree through its own
manifest; no skill is duplicated or rewritten per host. The `tasachii-tools` bundle is a tenth
plugin whose manifests list every skill folder, so one install brings all 17 skills.

| Host | What it reads | Install | Explicit use | Checked here |
| --- | --- | --- | --- | --- |
| Claude Code | `.claude-plugin/marketplace.json` and `plugins/<plugin>/.claude-plugin/plugin.json` | `/plugin marketplace add Tasachii/Tasachii-Tools`, then `/plugin install <plugin>@tasachii-tools` | `/craft-readme:craft-readme`, `/craft-mind:decide` | `claude plugin validate` and a real install, Claude Code 2.1.336, 2026-12-04 |
| Antigravity | `plugin.json` (bundle) or `plugins/<plugin>/plugin.json` | `agy plugin install https://github.com/Tasachii/Tasachii-Tools`, or a plugin folder | Ask for the skill by name, or let its description match | `agy plugin validate --strict`, a real install, and a session that used the skills, `agy` 1.5.24, 2026-12-04 |
| Codex | `.agents/plugins/marketplace.json` and `plugins/<plugin>/.codex-plugin/plugin.json` | `codex plugin marketplace add Tasachii/Tasachii-Tools`, then `codex plugin add <plugin>@tasachii-tools` | Select the skill from `$` / the skill picker | A real install and a session that listed the 17 skills, Codex CLI 0.172.0, 2026-12-04 |
| Grok | The Claude Code catalog and manifests | `grok plugin marketplace add`, then `grok plugin install` | `/<skill-name>` | Not run — taken from xAI's documentation |
| ChatGPT | Generated `dist/chatgpt/<skill>.md` | Attach the file | "Use the attached `<skill>` guide for…" | Exporter tests only |

Natural-language examples such as "fix readme" or "make a deck" are intent hints. They are not
additional registered slash commands. Use the host's explicit skill selector for reliable routing.

## One source, separate manifests

```text
.claude-plugin/marketplace.json          # source catalog for the repository
.agents/plugins/marketplace.json        # generated Codex catalog
plugin.json                             # generated bundle manifest (Antigravity)
.codex-plugin/plugin.json               # generated bundle manifest (Codex)
plugins/<plugin>/
  .claude-plugin/plugin.json            # source: identity, version, links, keywords
  .codex-plugin/plugin.json             # generated Codex manifest
  plugin.json                          # generated Agent Plugins manifest (Antigravity loads this)
  skills/<skill>/
    SKILL.md                           # shared workflow
    references/                        # optional companion material
    scripts/                           # optional local checkers
```

Run `python3 scripts/sync-manifests.py` after changing a source manifest. `--check` and the main
guard runner reject stale generated metadata, a source manifest with a missing field, a
generated manifest left behind by a removed plugin, and a bundle whose skill list or version has
fallen behind.

The bundle is the catalog entry whose `source` is `./`. Claude Code reads its `skills` list from
the catalog (`strict: false`); Antigravity and Codex read the same list from the two root
manifests. The root `plugin.json` carries no Agent Plugins `$schema`, because in that mode
Antigravity ignores a `skills` list.

## Antigravity

Each plugin's root `plugin.json` follows the
[Agent Plugins 1.0.0 schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json), which
forbids unknown top-level fields. Antigravity loads it as a native plugin and discovers the
`skills/` folder beside it.

```bash
# everything
agy plugin install https://github.com/Tasachii/Tasachii-Tools

# one plugin
agy plugin install https://github.com/Tasachii/Tasachii-Tools/tree/main/plugins/craft-html

# through the installer
bash scripts/install.sh --tool antigravity          # GitHub
bash scripts/install.sh --tool antigravity --local  # this checkout
```

Antigravity copies the folder it is given, so install a checkout through the installer rather
than by path: it passes a clean copy — tracked and untracked files, nothing Git ignores — where a
plain path would also carry `.git` and `node_modules`.

| Topic | Behaviour |
| --- | --- |
| Marketplace | `agy plugin` has no command for adding a third-party catalog, and Antigravity's own catalogs list each plugin as an archive URL with a `sha256`. This repository therefore ships no Antigravity catalog; plugins install one folder at a time. |
| Body size | Antigravity loads the first 24,000 bytes of a `SKILL.md` body. `check-hosts.py` fails any skill above that; longer material lives in `references/`. |
| Skill list | Antigravity lists skills inside a shared context budget and drops entries when it overflows. On the test machine, 254 enabled skills lost 111 from the list and 109 lost none; at 126, the skills dropped had descriptions of 784–1,059 bytes, among the longest installed. `check-hosts.py` therefore holds every description to 700 bytes. Disable plugins you do not use (`agy plugin disable <name>`). |
| Bundled scripts | `CLAUDE_PLUGIN_ROOT` is not set. Skills that run a shipped script state the fallback, and an installed `craft-html` resolved its checker relative to its own `SKILL.md`. |
| Validation | `agy plugin validate --strict plugins/<plugin>` checks a plugin the way the loader reads it. |

## Grok

Nothing in this section was run: the `grok` CLI was not installed when this page was written.
The statements come from xAI's documentation.

- Grok reads Claude Code marketplaces, plugins, and skills without extra setup, and loads skills
  from an enabled plugin's `skills/` folder
  ([Skills, plugins, and marketplaces](https://docs.x.ai/build/features/skills-plugins-marketplaces.md)).
- The CLI provides `grok plugin marketplace <list|add|remove|update>` and
  `grok plugin <list|install|uninstall|update|enable|disable|details|validate>`
  ([CLI reference](https://docs.x.ai/build/cli/reference.md)).
- `grok inspect` lists the rules, skills, and plugins a session actually loaded.

```bash
grok plugin marketplace add Tasachii/Tasachii-Tools
grok plugin install tasachii-tools
grok inspect
```

The `owner/repo` argument form is documented for the 1.x CLI; confirm it on your version with
`grok plugin marketplace add --help`. Two limits come from the public 1.x source: a skill
description is cut at 1,024 characters, and a plugin or skill name is at most 64 lowercase
characters, digits, and hyphens. `check-hosts.py` keeps descriptions well under the first, and
`sync-manifests.py` enforces the second for plugin names.

## Runtime rules

Every skill carries the same `## Host compatibility` block, kept identical by
`python3 scripts/check-hosts.py --write`. The block and the skills follow these rules:

- Resolve companion files relative to the loaded skill's directory. `${CLAUDE_PLUGIN_ROOT}` is a
  Claude Code convenience; a skill that uses it must say what to do when it is unset.
- Use the shell, browser, file, and question tools the host exposes rather than a vendor's tool name.
- Check capabilities before executing. Report unavailable checks and evidence gaps explicitly.
- Remote coding environments have their own filesystem and localhost. Do not equate them with
  the user's computer; `craft-caffe` specifically needs local macOS execution.
- Use independent reviewers only when subagents exist. Otherwise label separate passes as self-review.
- These are instruction packages. They do not add a hosted service or telemetry, but model
  processing and any connected tools follow the host provider's data and permission policies.

## References

- [Claude Code plugins](https://code.claude.com/docs/en/plugins) — plugin layout and namespaced skills.
- [Claude Code marketplaces](https://code.claude.com/docs/en/plugin-marketplaces) — catalogs and installation.
- [Agent Plugins manifest schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json) — the portable `plugin.json`.
- [OpenAI plugins](https://learn.chatgpt.com/docs/plugins) — plugin packages and installation.
- [OpenAI skills](https://learn.chatgpt.com/docs/build-skills) — building and invoking skills.
- [xAI skills, plugins, and marketplaces](https://docs.x.ai/build/features/skills-plugins-marketplaces.md) — Grok discovery paths and Claude Code compatibility.
- [ChatGPT upload workflow](chatgpt.md) — using the guides without plugin installation.
