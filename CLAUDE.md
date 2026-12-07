# CLAUDE.md — Treespeak

## Identity

Treespeak, the live repo-as-plant viewer, packaged as a Claude Code plugin (skill + MCP server) served from the marketplace at this repo's root, consumed by any git repository, with an optional `.treespeak.json` at that repository's root. Renamed from the-growing-tree on 2026-10-16; the old config file name and state directory are still read.

## Rules

- The drawing in `plugin/server/tree_watch.html` follows `docs/technobotanical_drawing_methodology.md`. Changes to its layout, colours, geometry or interaction are the maintainer's decision; open an issue before a pull request.
- The getreticle mark at the lower right of the drawing is the maker's mark and is drawn on every surface (page, PNG export, action picture, embed). It belongs to Niv Dvir and is not licensed with the code.
- `plugin/server/treespeak.py` and `tree_watch.py` stay stdlib Python (>= 3.7) plus `git`.
- `mcp` is the only dependency and lives in `~/.treespeak/venv`, never inside the plugin directory.
- Per-repo state (start date, pid, port, log) lives under `~/.treespeak/<repo-id>/`.
- Bump `plugin/.claude-plugin/plugin.json` on every change that must reach the installed copy.
- The layout must stay stable under a day's work and `relayout` must stay a fixed point; run `lab/stability.py` after any layout change.

## Two zones

- `plugin/` is the product: what the marketplace ships (`source: ./plugin`), whole. Nothing in it exists for experiments.
- `lab/` is the laboratory: the workbench (`lab/workbench.py`) wraps the viewer's box in toolbars of orthogonal arguments, one realm per toolbar, redrawing live; `lab/trial.py` records recipes side by side. Never shipped, never imported by the product; free to depend on playwright and pytest.
- The lab never edits `plugin/server/tree_watch.html`; it builds its pages from it at run time, and at default values the workbench canvas is byte-identical to the product's.
- `lab/outcomes/` is generated and ignored by git.

## Evidence

`docs/design-record.md` holds the project's own measurements; a row there needs a measurement behind it. `KNOWLEDGE_BASE.md` holds the external evidence, one claim per entry, each with a direct citation and URL, tagged EXPERIMENT / THEORY / DOCTRINE / NOT ESTABLISHED.

## Commit style

One line, `path: what`, verb first.

## No comment noise

Comments only for a dated fact or a footgun; removed code leaves no pointer.

## Language

Code, comments, documentation, commit messages, issues and pull requests are in English.
