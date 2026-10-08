---
name: growing-tree
description: This skill should be used when the user asks to see the repo as a tree, to watch the tree grow, to start or stop the growing tree, which files are fat, where the hotspots are, what grew since start, or for architecture facts about this repository.
---

# The growing tree

A live drawing of a git repository as a plant, plus four MCP tools that read the
same numbers the drawing is made of.

## What the picture shows

- Branches are directories, leaves are files; a leaf's area is its written lines.
- A branch's thickness is the lines it carries, base to tip.
- Hollow leaves are generated, vendored or data files — present, not credited.
- Every technology keeps the colour GitHub shows beside it (Python blue, JavaScript yellow, C++ pink, Rust tan, Go cyan, Java brown, Ruby dark red): a limb's wood is the colour of what it is mostly made of, a leaf's outline is its own file's colour, and the fill stays with git state. The "Made of" card lists the technologies with their colours and shares for the whole tree or the focused limb.
- A file's role shows on its blade: a header or declaration is flat-sided, a test is toothed. Each technology family also has a foliage habit (needles for the C family, opposite pairs for the Java family, fronds for the web, scales for config, drooping leaves for prose, broad leaves for scripting); length carries lines in every habit. The tip names a leaf's technology and role, and what a limb is mostly made of.
- A red rim marks a file over the warn line; orange dashes mark a hotspot, churn times size.
- A green tint marks growth since the start date; a halo marks anything touched in the last 60 s.
- Hover a leaf, branch or twig for its name; click a branch to focus it, Escape to go up.
- On touch, a tap does what a hover does; a second tap on the same branch or twig focuses it, and a tap on empty ground clears.
- The "file tree" button beside the breadcrumb adds a classic collapsible directory list left of the drawing; hovering a row lights its leaf or branch and hovering the drawing lights its row. The button removes it again; the choice is remembered per browser.

## The tools

- `tree_start(repo, port)` — start the viewer and hand the user the URL. Use when
  they want to watch. Returns the standing viewer with `started: false` if one already runs.
- `tree_status(repo)` — is it running, on which port, and what it last drew; also sees a viewer a launcher or a hand-run command already started on the repo's configured port.
- `tree_stop(repo)` — stop the viewer this plugin started.
- `tree_snapshot(repo, facts, files)` — the facts alone: summary, fat files, thin and
  fat directories, hotspots, grown and new since start. Use for every architecture
  question. It never starts a server.

Read facts through `tree_snapshot`. Never scrape the page or the `/data` route.

## `.growing-tree.json` at the repository root

| Key | Default | Meaning |
|---|---|---|
| `port` | `8770` | Port the viewer listens on. |
| `start` | first run, remembered under the state dir | Growth is measured from this `YYYY-MM-DD HH:MM`. |
| `trunk` | the repo folder name | Name on the trunk and in the page title. |
| `skip` | `[]` | Path prefixes left out entirely. |
| `skip_segments` | `node_modules`, `dist`, `build`, `.build`, `.angular`, `target`, `venv`, `.venv`, `__pycache__`, `.pytest_cache`, `.ruff_cache` | Directory names left out at any depth. |
| `keep` | `[]` | Globs rescued from `skip` and `skip_segments`. |
| `kinds` | generated, vendored, data | Per kind, `names` / `suffixes` / `segments` / `prefixes`; a kind given here replaces that kind's defaults whole. |
| `leaf_cap` | `24` | Direct files above which a directory counts as fat. A directory in the top 5 % by authored lines (at least one) counts as fat too. |
| `warn_lines` | `400` | Lines above which a file gets the red rim and counts as fat. |
| `max_read` | `2097152` | Bytes read per file when counting lines. |

## The viewer as a project's preview server

A project that wants the tree in its Browser pane adds to `.claude/launch.json`:

```json
{ "version": "0.0.1", "configurations": [
  { "name": "tree", "runtimeExecutable": "/opt/homebrew/bin/python3",
    "runtimeArgs": ["/Users/guydvir/the-growing-tree/plugin/server/tree_watch.py",
                    "--repo", "/path/to/the/project", "--port", "8770"],
    "port": 8770 } ] }
```

Point `runtimeArgs` at this source tree, not at the versioned plugin cache: the cache
path carries a version number and dies at the next bump.

## After changing anything under `plugin/`

Bump `plugin/.claude-plugin/plugin.json`, then:

```
claude plugin marketplace update the-growing-tree-marketplace
claude plugin update the-growing-tree@the-growing-tree-marketplace
```
