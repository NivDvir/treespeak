# CLAUDE.md — the-growing-tree

## Identity

The live repo-as-plant viewer, packaged as a Claude Code plugin (skill + MCP server) served from the local marketplace at this repo's root, consumed by any git repository, with an optional `.growing-tree.json` at that repository's root.

## Rules

- The drawing in `plugin/server/tree_watch.html` changes only on Niv's word (layout, colours, geometry, interaction).
- `plugin/server/growing_tree.py` and `tree_watch.py` stay stdlib Python (>= 3.7) plus `git`.
- `mcp` is the only dependency and lives in `~/.the-growing-tree/venv`, never inside the plugin directory.
- Per-repo state (start date, pid, port, log) lives under `~/.the-growing-tree/<repo-id>/`.
- Bump `plugin/.claude-plugin/plugin.json` on every change that must reach the installed copy, then run `claude plugin marketplace update the-growing-tree-marketplace && claude plugin update the-growing-tree@the-growing-tree-marketplace`.
- The launcher recipe in README points at this source tree, not the versioned cache.
- This head owns its `[SELF]` row in `~/.claude/PROJECT_REGISTRY.md` (written 2026-09-11).
- Ruling (Niv, 2026-09-11): a repository that installs this plugin is a user of a tool, like any third-party MCP server or skill. It is not a peer, no registry relation or convergence is recorded with it, and nothing about it changes whether the tool is home-made or external.

## Two zones

- `plugin/` is the product: what the marketplace ships (`source: ./plugin`), whole. Nothing in it exists for experiments.
- `lab/` is the laboratory: the workbench (`lab/workbench.py`) wraps the viewer's box in toolbars of orthogonal arguments, one realm per toolbar, redrawing live; `lab/trial.py` records recipes side by side. Never shipped, never imported by the product; free to depend on playwright and pytest.
- The lab never edits `plugin/server/tree_watch.html`; it builds its pages from it at run time, and at default values the workbench canvas is byte-identical to the product's. A setting enters the product only on Niv's word, as an ordinary product change with a version bump.
- `lab/outcomes/` is generated and ignored by git.

## Knowledge base

`KNOWLEDGE_BASE.md` holds the external evidence this project's design choices draw on — one claim per entry, each with a direct citation and URL, tagged EXPERIMENT / THEORY / DOCTRINE / NOT ESTABLISHED. No invented confidence percentages: a claim either cites a controlled experiment, cites a theoretical framework, or is marked as untested. `lab/strategies/*/strategy.json` is this project's own experiment log — each entry's `hypothesis` field is a working hypothesis in exactly the KNOWLEDGE_BASE sense, graduated to the product only on Niv's word per the recipe in `lab/README.md`.

## Commit style

One line, `path: what`, verb first.

## No comment noise

Comments only for a dated fact or a footgun; removed code leaves no pointer.

## Language convention for this project

**All internal project files, code, documentation, git commits, and PRs must be in English.** This includes:
- Source code comments and docstrings
- Git commit messages  
- Configuration files and their documentation
- Issue/PR descriptions and code review comments
- Design documents and technical specifications
- Variable names, function names, and class names

**Reasoning:** This project is consumed by international users and developers. English ensures consistency, searchability, and accessibility across all future sessions and contributors. Chat conversations (this session) may mix languages, but project artifacts must be English-only.

**Enforcement:** All future sessions will apply this rule without need for re-statement.
