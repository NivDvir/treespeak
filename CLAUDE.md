# CLAUDE.md — Treespeak

## Identity

Treespeak, the live repo-as-plant viewer, packaged as a Claude Code plugin (skill + MCP server) served from the local marketplace at this repo's root, consumed by any git repository, with an optional `.treespeak.json` at that repository's root.

## Rules

- The drawing in `plugin/server/tree_watch.html` changes only on Niv's word (layout, colours, geometry, interaction).
- `plugin/server/treespeak.py` and `tree_watch.py` stay stdlib Python (>= 3.7) plus `git`.
- `mcp` is the only dependency and lives in `~/.treespeak/venv`, never inside the plugin directory.
- Per-repo state (start date, pid, port, log) lives under `~/.treespeak/<repo-id>/`.
- Bump `plugin/.claude-plugin/plugin.json` on every change that must reach the installed copy, then run `claude plugin marketplace update treespeak-marketplace && claude plugin update treespeak@treespeak-marketplace`.
- This head owns its `[SELF]` row in `~/.claude/PROJECT_REGISTRY.md` (written 2026-09-11).
- Ruling (Niv, 2026-09-11): a repository that installs this plugin is a user of a tool, like any third-party MCP server or skill. It is not a peer, no registry relation or convergence is recorded with it, and nothing about it changes whether the tool is home-made or external.
- Ruling (Niv, 2026-09-13): the drawing rule holds even when the output is identical to the pixel.
- Ruling (Niv, 2026-09-14): the drawing lies *under* the file list, not beside it. `treelist.inset()` is gone; the canvas sits at `--wm` opacity when the list is mounted and every row carries a halo. Shipped in 0.5.12.
- Ruling (Niv, 2026-09-15): the effect this project is betting on is **chunking, not datum extraction** — a lawful drawing that can be learned until a break in it is felt, per `KNOWLEDGE_BASE.md` section G. A gate that measures how fast a reader extracts a value is measuring the wrong thing. It follows that **`relayout` must stay a fixed point and the layout must stay stable under a day's work**: chunks cannot form against a drawing that moves. Measured 2026-09-15 — one new file moves 3% of leaves by more than two pixels. Nothing may be added that breaks this.
- Ruling (Niv, 2026-10-08): the drawing makes an associative link between the visible nature of the tree's parts and the technology of the code they hold, and the link is the technology's own brand, drawn as its icon: a leaf *is* the icon (Angular's red shield with the A, TypeScript's blue TS, Python's blue and yellow, the C family's hexagons, and so on), sized by its lines, with git state as a ring around it and an untouched icon faded. A limb's wood is the icon colour of what it is mostly made of, and a "Made of" card lists the technologies with their icons and shares. Invented botanical codes (a tint per family, a habit per family) were tried first and associated with nothing; the twig habits remain as placement, and the roles (header or declaration a cut corner, test a tick) as marks on the icon. Everything is a function of file names alone, so the drawing stays lawful. This reverses the plan's earlier finding that hue cannot name the language: it could not name it across repositories to a cold reader, and it is not asked to; the icon names it to anyone who has seen the brand. Shipped in 0.5.13; measured by `lab/gate_e.py --habits` and `lab/ladder.py --bark`. Same day, fifth word: the icon's shape goes and the leaf comes back — a known technology's leaf is the lens blade on its petiole at its habit's angle, painted in the brand's colours (two-tone brands split along the midrib) with the brand's letters along the blade or its mark at the centre; git state is the blade's outline, a header is the half leaf, a test the toothed one. Shipped in 0.5.14; `lab/gate_e.py --roles` measures the branded blade beside the lens. Sixth word, same day: a brand that already supplies a leaf-like polygon keeps it in the botanical view (Angular's, HTML5's and CSS3's shields, Vue's V, Ruby's gem), hung from the stalk by its flat edge and turned at the habit's angle like every other leaf, its letters standing as the icon stands; the only fault with the icon cut's shields was that their angle had nothing to do with where they joined the branch. Shipped in 0.5.15. Seventh word (2026-10-09): the branches themselves a little rounder, less sharp — every limb segment is a tapered capsule with rounded ends, so joints are smooth knees; the wood of one colour and alpha is filled in a single pass so the overlaps at the knees do not darken; the edge line stays on the sides only. Layout untouched. Shipped in 0.5.16. Eighth word (2026-10-09): improve the mathematics of the spread — the golden-angle slots go; a directory's children fan as a leader and sectors (the heaviest continues the parent's line, the rest alternate by rank, each with a sector proportional to the square root of its file count), a single child goes straight, and a mild tropism pulls limbs toward up. Under the 2026-09-15 ruling the fan must not turn under a day's work, so each child's place is cached by key with the order, a newcomer takes the fan's outer edge, and the drawing's scale is kept between layouts while it still fits; `lab/stability.py` measures both and the fixed point, predictions first. Shipped in 0.5.17.
- Ruling (Niv, 2026-10-16): the drawing is a background for interfaces that already exist, a Finder window or a repository page, not a destination of its own; it adds what a programmer grasps at a glance about how the code spreads over files and directories, the technology first. The first two consequences: an embed mode (`?bare=1`, transparent, chrome-free, a `postMessage` bridge so a host list and the drawing light each other) and a PNG export (a button on the page, `--png` on the command line, `tree_export` for Claude; a Chrome on the machine renders the file, none is bundled). Default rendering pixel-identical. Shipped in 0.5.18.
- Ruling (Niv, 2026-10-16): the project is **Treespeak**. The name answers Elon Musk's line that to an AI communicating at terabits per second, talking to a human at bits per second is like talking to a tree (World AI Conference, Shanghai, 29 Aug 2019; verbatim on the Lex Fridman Podcast #438, 2 Aug 2024). In his line the human is the tree, and the name keeps that direction: the drawing is the human's side of the conversation, a lawful picture read at human speed. Musk is quoted with attribution and never implied to endorse anything. Renamed from the-growing-tree everywhere: plugin, marketplace, MCP server, skill, module (`treespeak.py`), config file (`.treespeak.json`; `.growing-tree.json` still read when the new name is absent), state dir (`~/.treespeak`; an existing `~/.the-growing-tree` is moved there once), env var `TREESPEAK_BROWSER`, storage key. Shipped in 0.6.0.
- Same day (Niv, 2026-10-16): the bridge speaks only to the origin named by `?host=`; without it the page posts nothing and hears nothing, and `host=null` is the file host and the weakest setting. The tab reads `<trunk> · Treespeak`. Shipped in 0.6.0, the bridge rule also in 0.5.18.
- Ruling (Niv, 2026-10-18): Treespeak is licensed under the PolyForm Noncommercial License 1.0.0 (`LICENSE.md` at the root, a copy in `plugin/LICENSE.md` so the shipped plugin carries it, `"license"` in `plugin.json`); commercial use only under a separate license from Niv. The code is Niv's: commits and PRs carry no assistant attribution of any kind, and the history was rewritten to that end the same day. Shipped in 0.6.2; the notice names Niv Dvir (GitHub NivDvir) since 0.6.3.
- Ruling (Niv, 2026-10-18): a stranger must be able to install it. A launcher shim at `~/.treespeak/bin/treespeak` (`treespeak.cmd` on Windows) is rewritten at every MCP server start so `launch.json` recipes survive version bumps; the Python is Windows-safe (`os.kill(pid, 0)` is TerminateProcess there, so liveness goes through `OpenProcess`); `tree_init` proposes a `.treespeak.json` from the heavy directories (at least 20 files, under a fifth authored) and never from `.gitignore`, since ignored files never enter the drawing. Shipped in 0.7.0.
- Ruling (Niv, 2026-11-11): the daily loop first. Growth can be measured from a commit, not only a date: `since` is `branch` (the merge base with the default branch), `tag`, `ref:<rev>` or a date, in `.treespeak.json`, `--since`, `tree_start` and `tree_snapshot`; a preset that cannot resolve falls back to `start`. `tree_snapshot` is compact by default (`limit` 20, `depth` 2, `path`, `counts`). The page and the snapshot it reads are unchanged. Shipped in 0.8.0.
- Ruling (Niv, 2026-11-25): the look is frozen at 0.8.0 from 2026-11-25 until Gate F′ is sat (earliest 2026-12-19; day 1 moved to 2026-11-28), so the learning the gate tests can happen. Nothing may change this repository's drawing: `tree_watch.html`, which files enter it, how lines, state and growth are counted, its `.treespeak.json` and its growth start or `since`. Exposure day 1 is the first day after 0.8.0 is installed. A change is allowed when `lab/pixeldiff.py` shows zero differing pixels and this repository's snapshot is unchanged. Lab realms stay off this repository's drawing until the sitting. The protocol and the exceptions are in `PLAN.md`, "The look is frozen" and Stage F′.
- Ruling (Niv, 2026-12-05): a still picture carries no halo. The halo marks a file touched in the last minute, and a fresh checkout stamps every file with the present, so the PR comment's picture was every leaf under a disc. The PNG export (`--png`, `tree_export`, the action) serves the snapshot with no touch times; `tree_watch.html` and the live page are unchanged. Shipped in 0.8.6.

## Two zones

- `plugin/` is the product: what the marketplace ships (`source: ./plugin`), whole. Nothing in it exists for experiments.
- `lab/` is the laboratory: the workbench (`lab/workbench.py`) wraps the viewer's box in toolbars of orthogonal arguments, one realm per toolbar, redrawing live; `lab/trial.py` records recipes side by side. Never shipped, never imported by the product; free to depend on playwright and pytest.
- The lab never edits `plugin/server/tree_watch.html`; it builds its pages from it at run time, and at default values the workbench canvas is byte-identical to the product's. A setting enters the product only on Niv's word, as an ordinary product change with a version bump.
- `lab/outcomes/` is generated and ignored by git.

## Plan

`PLAN.md` is the live plan: the vision, what is settled and by what measurement, and the gates
in order. It is the project's own evidence; `KNOWLEDGE_BASE.md` is the outside world's. A row in
the settled table needs a measurement behind it, and a gate that cannot fail is not a gate — two
of them were found and rebuilt on 2026-09-14.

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
