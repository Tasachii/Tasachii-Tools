# Tasachii-Tools — install guide

Claude Code installation guide for the Tasachii-Tools shared skill collection.
For Antigravity, Codex, Grok, and ChatGPT, see [Install](../README.md#install).

## Add the marketplace

From GitHub:

```text
/plugin marketplace add Tasachii/Tasachii-Tools
```

Locally, before pushing:

```text
/plugin marketplace add .
```

## Install everything

```text
/plugin install tasachii-tools@tasachii-tools
```

`tasachii-tools` is one plugin holding all 17 skills. Install it, or the single plugins below —
not both, or the same skill loads twice.

## Install a single plugin

```text
/plugin install craft-readme@tasachii-tools
/plugin install craft-caffe@tasachii-tools
/plugin install craft-qa@tasachii-tools
/plugin install craft-slides@tasachii-tools
/plugin install craft-html@tasachii-tools
/plugin install craft-mind@tasachii-tools
/plugin install craft-data@tasachii-tools
/plugin install craft-stack@tasachii-tools
/plugin install craft-teach@tasachii-tools
```

Use the namespaced skill command, such as `/craft-readme:craft-readme` or
`/craft-mind:decide`, after installation. Natural-language prompts are also supported as intent
hints. Short examples such as `/qa` are not additional registered slash commands.

## Use with another host

The skill files are shared; each host reads them through its own manifest.

| Host | Install |
| --- | --- |
| Antigravity | `agy plugin install https://github.com/Tasachii/Tasachii-Tools` |
| Codex | `codex plugin marketplace add Tasachii/Tasachii-Tools`, then `codex plugin add tasachii-tools@tasachii-tools` |
| ChatGPT | `python3 scripts/export-chatgpt.py --skill craft-readme`, then attach the generated file |

From a checkout, `bash scripts/install.sh` installs `tasachii-tools` into each CLI it finds
(`--tool claude`, `codex`, or `antigravity` picks one; `--local` uses unpublished changes).
See [Install](../README.md#install) and [Platform compatibility](../docs/compatibility.md).

## Plugins

| Plugin | Description |
| --- | --- |
| `craft-readme` | Create, rewrite, or update project READMEs in a calm, precise, fact-only house style — never invents facts. |
| `craft-caffe` | Keep the Mac awake for long jobs — a thin `caffeinate` wrapper with on / off / status. macOS only. |
| `craft-qa` | Smoke-test and QA a project, score it from four angles (CTO · tech lead · UX/UI · QA), and list every fixable flaw. Asks before fixing. |
| `craft-slides` | Build a self-contained HTML slide deck that designs itself around the topic — grounded in real content, Thai/English aware, with presenter notes and a 1920×1080 overflow/overlap self-check. |
| `craft-html` | Build a self-contained, responsive HTML page (landing page, one-pager, docs) that designs itself around the topic — grounded in real content, dark-mode + Thai/English aware, with a phone/tablet/desktop overflow self-check. |
| `craft-mind` | Thinking partners for adversarial plan review, weighted decisions, roadmaps, and tutoring. |
| `craft-data` | Data-engineering reviews for pipelines, SQL plans, data contracts, and interview practice. |
| `craft-stack` | Full-stack feature specs, API design, and query-driven database schema planning. |
| `craft-teach` | Build a zero → job-ready interactive HTML course on any topic — runnable sandboxes, missions, quizzes, and a four-lens review, shipped as one offline file. |

## License

MIT © Phasathat Jaruchitsophon
