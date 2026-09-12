# Tasachii-Tools — install guide

A personal Claude Code plugin marketplace by Phasathat Jaruchitsophon.

## Add the marketplace

From GitHub:

```text
/plugin marketplace add Tasachii/Tasachii-Tools
```

Locally, before pushing:

```text
/plugin marketplace add .
```

## Install a plugin

```text
/plugin install craft-readme@tasachii-tools
/plugin install craft-caffe@tasachii-tools
/plugin install craft-qa@tasachii-tools
/plugin install craft-slides@tasachii-tools
/plugin install craft-html@tasachii-tools
/plugin install craft-mind@tasachii-tools
/plugin install craft-data@tasachii-tools
/plugin install craft-ml@tasachii-tools
/plugin install craft-stack@tasachii-tools
/plugin install craft-uni@tasachii-tools
/plugin install craft-teach@tasachii-tools
```

Each skill triggers by intent, no flags — `tsc` / `/fix readme` for `craft-readme`, `/caffe` or
"keep awake" for `craft-caffe`, `/qa` or "score this project" for `craft-qa`, `/slides` or
"make a deck" for `craft-slides`, and `/html` or "make a landing page" for `craft-html`. The repo
README lists the full trigger set for each.

## Use with Codex

The same marketplace installs into [Codex](https://github.com/openai/codex) — it reads the same
plugin format. From a terminal:

```bash
codex plugin marketplace add Tasachii/Tasachii-Tools
codex plugin add craft-html@tasachii-tools     # …and any other plugin by name
```

Or install everything into whichever tools are on your PATH in one command:

```bash
scripts/install.sh            # auto-detects claude and codex, installs every plugin
scripts/install.sh --tool codex
```

Every skill is portable across both hosts; CI enforces it (`check-codex-compat.py`). See
[Using with Codex](../README.md#using-with-codex) in the main README.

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
| `craft-ml` | ML workflow discipline for baselines, leakage checks, and hypothesis-first experiment logs. |
| `craft-stack` | Full-stack feature specs, API design, and query-driven database schema planning. |
| `craft-uni` | Student tools for exam preparation, assignment plans, term maps, and instructor email. |
| `craft-teach` | Build a zero → job-ready interactive HTML course on any topic — runnable sandboxes, missions, quizzes, and a four-lens review, shipped as one offline file. |

## License

MIT © Phasathat Jaruchitsophon
