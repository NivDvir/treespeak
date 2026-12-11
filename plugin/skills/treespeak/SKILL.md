---
name: treespeak
description: This skill should be used when the user asks to see the repo as a tree, to set up Treespeak for this repository, to propose a .treespeak.json, to watch the tree grow, to start or stop Treespeak or the tree, to open Treespeak, which files are fat, where the hotspots are, what grew since start, or for architecture facts about this repository.
---

# Treespeak

A live drawing of a git repository as a plant, plus six MCP tools that read the
same numbers the drawing is made of, or write the drawing to a file.

## What the picture shows

- Branches are directories, leaves are files; a leaf's area is its written lines.
- A branch's thickness is the lines it carries, base to tip, flaring at the trunk's foot and narrowing at each collar; each side limb leaves its parent tangentially along a gentle curve, its ends are rounded, and naked shoot tips past the last leaf are trimmed. A directory's children fan out as a leader and sectors: the heaviest continues the parent's line, the rest alternate by rank with room proportional to the square root of their file counts; a single child goes straight. A day's work turns no limb: places are kept until a directory grows by a tenth, a newcomer takes the fan's edge, and the drawing keeps its scale while it still fits.
- Hollow leaves are generated, vendored or data files — present, not credited.
- A leaf wears its technology's brand: a natural leaf on its stalk, turned at its habit's angle, in the brand's colours with the brand's mark set under the blade's midrib (Angular's red shield with the A, TypeScript's blue TS, JavaScript's yellow JS, Python's blue and yellow with the two eyes, the C family's blues, Rust's gear, Java's cup, Ruby's gem, React's atom, Vue's V); an unknown technology keeps the plain lens leaf. A brand with a leaf-like shape of its own keeps it with gently bowed edges and a central midrib, hung from the stalk by its flat edge and turned with the twig: Angular's, HTML5's and CSS3's shields, Vue's V, Ruby's gem. Size is still lines. Git state is the leaf's outline, and an untouched leaf is desaturated into opaque matte pigment so limbs never bleed through it. A limb's wood is living bark tinted by what it is mostly made of and blended with its parent's wood. The "Made of" card draws each technology's leaf beside its share for the whole tree or the focused limb.
- A file's role shapes the blade: a header or declaration is a half leaf (or notched corner on a shield), a test has curved forward-swept serrations on both lens and polygon blades. Each technology family also keeps a twig habit (needles, pairs, fronds, scales, drooping, broad). The tip shows a leaf's own leaf and names its technology and role, and says what a limb is mostly made of. Zoomed in, lateral veins appear on broad blades and a tree under 2,500 parts is redrawn as vectors so leaves and letters stay crisp.
- On a crowded shoot the leaves lie shingled: one shallow angle, overlapping in order along the shoot, each showing a strip past the next. It says the directory is dense, nothing more.
- A smooth red hull rim marks a file over the warn line; smooth orange hull dashes mark a hotspot, churn times size.
- A green tint marks growth since the start date; a halo marks anything touched in the last 60 s.
- Hover a leaf, branch or twig for its name; click a branch to focus it, Escape to go up.
- On touch, a tap does what a hover does; a second tap on the same branch or twig focuses it, and a tap on empty ground clears.
- The "file tree" button beside the breadcrumb adds a classic collapsible directory list over the watermarked canvas, shifting the tree horizontally into the open space right of the list without changing its scale; hovering a row or part lights the hovered leaf or curved limb at full strength above the watermark. The button removes it again; the choice is remembered per browser.

## The tools

- `tree_start(repo, port, since)` — start the viewer and hand the user the URL. Use when
  they want to watch. Returns the standing viewer with `started: false` if one already runs.
- `tree_status(repo)` — is it running, on which port, and what it last drew; also sees a viewer a launcher or a hand-run command already started on the repo's configured port.
- `tree_stop(repo)` — stop the viewer this plugin started.
- `tree_snapshot(repo, facts, files, since, path, limit, depth)` — the facts alone: summary, fat files, thin and
  fat directories, hotspots, grown and new since start. Use for every architecture
  question. It never starts a server. It is compact by default: each list cut to `limit` (20),
  directories to `depth` (2) levels, `path` narrows everything to one directory, `counts` says how
  many entries each list had before the cut; `limit=0, depth=0` gives everything.
  Ask narrow: pass `path` for one directory and read `counts` before asking for more.
- `tree_export(repo, path, width, height, scale, theme, focus)` — write the drawing to a PNG
  and return its path, size and bytes. By default the file is `tree.png` under the repo's state
  dir, never inside the repository. Needs a Chrome or Chromium on the machine (or
  `TREESPEAK_BROWSER`); without one it returns an error and a hint.
- `tree_init(repo, write)` — propose a `.treespeak.json` (trunk, port, and `skip` for directories that are mostly data, generated or vendored), list those heavy directories, and give the `launch.json` recipe; `write=True` writes the file when none exists.

Read facts through `tree_snapshot`. Never scrape the page or the `/data` route.

## Before finishing a coding task

When the task added or grew several files, call `tree_snapshot` with its compact defaults before
finishing, and report in one or two lines any file the change pushed over the warn line (in
`fat_files`, and in `new_since_start` or `grown_since_start`) and any directory newly in
`fat_dirs`. If there is none, say nothing about it.

## Embedding

The page with `?bare=1` is the canvas alone on a transparent background, to lie under a list
that already exists; `theme=light|dark` and `focus=<directory>` set the theme and the focus.
With `host=<origin>` it talks to a parent of that origin over `postMessage` (`type: 'treespeak'`),
and without `host` it says and hears nothing; `host=null` is for a host opened from a file and is
the weakest setting. The parent sends
`hover`, `clear`, `focus` and `export` actions, the page sends `hover`, `focus` and `ready`
events. The README's "Embedding the drawing under another interface" has the whole protocol.

## `.treespeak.json` at the repository root

| Key | Default | Meaning |
|---|---|---|
| `port` | `8770` | Port the viewer listens on. |
| `start` | first run, remembered under the state dir | Growth is measured from this `YYYY-MM-DD HH:MM`. |
| `since` | absent | Measure growth from a commit instead of a date: `branch` (the merge base with the default branch), `tag` (the nearest tag), `ref:<rev>`, or a date. Overrides `start`. A preset that cannot resolve falls back to `start`. An explicit `--start` or `--since` on the command line beats the file. |
| `trunk` | the repo folder name | Name on the trunk; the browser tab reads `<trunk> · Treespeak`. |
| `skip` | `[]` | Path prefixes left out entirely. |
| `skip_segments` | `node_modules`, `dist`, `build`, `.build`, `.angular`, `target`, `venv`, `.venv`, `__pycache__`, `.pytest_cache`, `.ruff_cache` | Directory names left out at any depth. |
| `keep` | `[]` | Globs rescued from `skip` and `skip_segments`. |
| `kinds` | generated, vendored, data | Per kind, `names` / `suffixes` / `segments` / `prefixes`; a kind given here replaces that kind's defaults whole. |
| `leaf_cap` | `24` | Direct files above which a directory counts as fat. A directory in the top 5 % by authored lines (at least one) counts as fat too. |
| `warn_lines` | `400` | Lines above which a file gets the dark ring and counts as fat. |
| `max_read` | `2097152` | Bytes read per file when counting lines. |

## The viewer as a project's preview server

A project that wants the tree in its Browser pane adds to `.claude/launch.json`:

```json
{ "version": "0.0.1", "configurations": [
  { "name": "tree", "runtimeExecutable": "/Users/<you>/.treespeak/bin/treespeak",
    "runtimeArgs": ["--repo", "/path/to/the/project", "--port", "8770"],
    "port": 8770 } ] }
```

`~/.treespeak/bin/treespeak` (`treespeak.cmd` on Windows) is a one-line launcher the MCP server rewrites every time it starts, so it always points at the installed plugin and survives version bumps; write the home directory out in full. `tree_init` returns this recipe filled in.

## After changing anything under `plugin/`

Bump `plugin/.claude-plugin/plugin.json`, then:

```
claude plugin marketplace update treespeak-marketplace
claude plugin update treespeak@treespeak-marketplace
```
