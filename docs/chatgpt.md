# Using Tasachii-Tools with ChatGPT

Choose the path your ChatGPT environment supports. The repository contains plugin packages
and an uploadable-guide exporter; adding the GitHub URL to a chat does not install a plugin.

## Plugin-capable ChatGPT environments

Each plugin contains a portable `plugin.json`, a Codex compatibility manifest, and the same
`skills/` directory used by Claude Code. OpenAI documents local marketplaces for development
and the shared plugin directory for distribution. Install through the plugin interface available
to your account, then start a new conversation and select the enabled skill. This repository
change does not publish a listing or grant workspace permissions.

See [OpenAI's plugin packaging and installation guidance](https://developers.openai.com/es-419/docs/build-plugins).
If you do not have a plugin installation surface, use the upload workflow below.

## Upload a self-contained guide

From the repository root, with Python 3.10 or newer:

```bash
python3 scripts/export-chatgpt.py --list
python3 scripts/export-chatgpt.py --skill craft-readme
```

This writes `dist/chatgpt/craft-readme.md`. It contains the workflow and every shipped companion
reference, template, stylesheet, and script as labelled text. The exporter does not execute those
scripts or upload anything. Generate all skills by omitting `--skill`, or repeat the option to
select several. `--output /path/to/folder` changes the destination; unrelated files are retained.
Generated guide files with the same name are replaced when you export again.

1. Attach the generated Markdown file to a conversation, or add it to a ChatGPT Project.
2. Attach the actual task inputs: relevant repository files, lecture slides, query plans, or notes.
3. Explicitly ask ChatGPT to use the guide. A file upload does not register a slash command or skill handle.

Example prompt:

```text
Use the craft-readme workflow in the attached Tasachii-Tools guide.
Update the README using only the project files I provide.
Ask for missing evidence, and mark checks you could not run as "not run".
```

For a Project, use this as the project instruction:

```text
When I ask to use a Tasachii-Tools workflow, read the corresponding uploaded guide,
including its ChatGPT capability boundary and relevant companion sections.
Apply it to the files and tools actually available here. Do not invent access,
execution results, independent reviewers, or saved memory.
```

Upload only the guides needed for the task. Available upload limits and tools depend on your
account. Projects combine uploaded context with project-specific instructions; see
[Projects in ChatGPT](https://help.openai.com/en/articles/10169521-projects-in-chatgpt).

## What carries over

| Workflow | ChatGPT with uploaded guides | Requires additional execution access |
| --- | --- | --- |
| Writing, planning, decisions, tutoring, exam prep | Work from the supplied material and return a draft, plan, lesson, or practice questions. | Current facts still need browsing or supplied sources. |
| README, feature/API/schema design, code review | Review uploaded code and propose concrete changes. | Editing your checkout and running its checks need a connected execution environment. |
| HTML pages, slides, courses | Generate code or an attachment when file creation is available. | Browser screenshots, overflow checks, and working sandboxes must actually be executed before being called verified. |
| SQL, pipelines, ML | Inspect provided code, data samples, plans, and logs. | Real query execution, benchmarks, training, and deployment require the corresponding tools and access. |
| `craft-caffe` | Explain local macOS commands. | Keeping your Mac awake requires a shell on that Mac; a hosted sandbox cannot do it. |

An uploaded script is reference text, not an installed tool. A local path or `localhost` in a
prompt does not connect ChatGPT to your machine. Without subagents, label staged review as
self-review. Without persistent storage, return progress notes for the user to save. Never mark
unexecuted checks as passed.
