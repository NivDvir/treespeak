# Contributing to Treespeak

Treespeak draws a git repository as a growing plant. It ships as a plugin (a skill and an MCP server) from the marketplace at this repository's root, and any git repository can use it, with an optional `.treespeak.json` at that repository's root.

## Before you open a pull request

- The drawing in `plugin/server/tree_watch.html` follows `docs/technobotanical_drawing_methodology.md`. Changes to its layout, colours, geometry or interaction are the maintainer's decision; open an issue first.
- The getreticle mark at the lower right of the drawing is the maker's mark and is drawn on every surface (page, PNG export, action picture, embed). It belongs to Niv Dvir and is not licensed with the code.
- `plugin/server/treespeak.py` and `tree_watch.py` stay stdlib Python (>= 3.7) plus `git`.
- `mcp` is the only dependency and lives in `~/.treespeak/venv`, never inside the plugin directory.
- Per-repo state (start date, pid, port, log) lives under `~/.treespeak/<repo-id>/`.
- Bump `plugin/.claude-plugin/plugin.json` on every change that must reach an installed copy.
- The layout must stay stable under a day's work and `relayout` must stay a fixed point; run `lab/stability.py` after any layout change.

## Two zones

- `plugin/` is the product: what the marketplace ships (`source: ./plugin`), whole. Nothing in it exists for experiments.
- `lab/` is the laboratory: the workbench (`lab/workbench.py`) wraps the viewer's box in toolbars of orthogonal arguments, one realm per toolbar, redrawing live; `lab/trial.py` records recipes side by side. It is never shipped and never imported by the product, and it is free to depend on playwright and pytest.
- The lab never edits `plugin/server/tree_watch.html`; it builds its pages from it at run time, and at default values the workbench canvas is byte-identical to the product's.
- `lab/outcomes/` is generated and ignored by git.

## Evidence

`docs/design-record.md` holds the project's own measurements; a row there needs a measurement behind it. `KNOWLEDGE_BASE.md` holds the external evidence, one claim per entry, each with a direct citation and URL, tagged EXPERIMENT / THEORY / DOCTRINE / NOT ESTABLISHED.

## Tests

`python3 -m pytest -q` from the root. The browser tests need Python `playwright` and a Chromium; without them they are skipped.

## Style

- Commits are one line, `path: what`, verb first.
- Comments only for a dated fact or a footgun; removed code leaves no pointer.
- Code, comments, documentation, commit messages, issues and pull requests are in English.
