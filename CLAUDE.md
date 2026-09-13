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

## Commit style

One line, `path: what`, verb first.

## No comment noise

Comments only for a dated fact or a footgun; removed code leaves no pointer.
