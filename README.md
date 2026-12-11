<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner-dark.png">
    <img src="docs/images/banner-light.png" width="800" alt="Treespeak: a git repository, drawn as a growing plant">
  </picture>
</h1>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/flask-dark.png">
    <img src="docs/images/flask-light.png" width="640" alt="Flask drawn by Treespeak 1.0.0: a blue Python trunk, a limb per directory, each file a leaf with its technology's icon at the base, outlined where it changed since June 2025, with folder callouts and a specimen bar">
  </picture>
  <br>
  <sub><a href="https://github.com/pallets/flask">pallets/flask</a> at <code>49943b5</code> (30 October 2026), growth since 1 June 2025:
  <code>tree_watch.py --repo flask --since 2025-06-01 --png flask.png --width 800 --height 760</code></sub>
</p>

> "If the AI can communicate at terabits per second, and you're communicating at bits per second, it's like talking to a tree."
>
> <sub>— Elon Musk, [Lex Fridman Podcast #438](https://lexfridman.com/elon-musk-and-neuralink-team-transcript/), 2 August 2024; first said at the [World AI Conference, Shanghai](https://www.businessinsider.com/elon-musk-human-computer-communication-sounds-like-whale-speech-ai-2019-8), 29 August 2019.</sub>

This is the tree. Treespeak draws a git repository as a growing plant, so you can see where the code is and what changed without reading it line by line.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/reading-dark.png">
    <img src="docs/images/reading-light.png" width="800" alt="Four close-ups of the drawing, each with one hand-drawn mark. A folder is a branch: limbs fork where directories do. A file is a leaf: its size is the lines written in it. Its base is the technology, each one in its own colours and letters. An outline is a change: green added, amber modified, blue moved, red deleted.">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/list-dark.png">
    <img src="docs/images/list-light.png" width="800" alt="On the left, Flask as the familiar expandable list of folders and files, each top-level folder in its own colour. On the right, the same repository drawn by Treespeak. A line in each folder's colour runs from the folder to its limb, which glows in that colour: tests, docs, src/flask and examples. A dotted line ties one file, app.py, to its leaf, and the three files at the root sit on the trunk.">
  </picture>
  <br>
  <sub>The list you already know, and the same files as a tree: every folder is a limb, every file a leaf on it. An illustration over a real drawing of <a href="https://github.com/pallets/flask">pallets/flask</a>; the colours and lines are added here to show the mapping.</sub>
</p>

It ships as a skill plus an MCP server for architecture-facts queries (fat files, thin or fat directories, hotspots by churn, growth since a start date). A "file tree" button adds a classic directory list over the watermarked canvas, shifting the tree into the open space beside the list and lighting hover at full strength both ways, with a thin accent curve tying the lit row to its leaf or limb.

## How to read the drawing

The drawing follows one specification, [`docs/technobotanical_drawing_methodology.md`](docs/technobotanical_drawing_methodology.md).
A file is an organ that is half desktop icon, half leaf. Its base is the technology's own tablet:
Angular's red shield with the white A, TypeScript's blue TS, Python's blue and yellow, a lined
document for prose, a data sheet for config, a plain lance for a technology the viewer does not
know. The rest sweeps to a leaf tip. Text and marks stay upright whichever way the leaf points.
Size is still lines. A file's role shapes the organ: an interface or a declaration has a blueprint
lower half, a test has a serrated edge and a tick, a deleted file is a dashed skeleton.

Git state sits apart from the body, as a soft aura, an outline and a calyx at the stalk (green
added, amber modified, blue moved, red deleted). Sap strands in the same colours run along the bark
from the trunk to every shoot that changed, so a day's work can be traced from the root. One ring
around a leaf marks a file that is too long or a hotspot. An untouched leaf is drawn in matte,
desaturated pigment, and the more so the further it is from the code: source keeps most of its
colour, a test less, and prose, config and data least. A leaf that changed keeps its full colour.

Where a shoot holds more leaves than it has room for, they lie at one shallow angle and overlap in
order, like shingles, each showing a strip past the next. A shoot keeps that state while it stays
crowded, and nothing else in the drawing moves for it.

A limb's bark is opaque and tinted by what the limb is mostly made of. A directory that only holds
one directory becomes a short internode that hands its name on, so a deep namespace chain does not
draw a bare pole. A directory's children fan out as leaders and sectors, weighted by their lines,
and a limb's girth follows the pipe model: it carries the area of what grows from it. Folder
callouts name the main limbs. The specimen bar under the tree gives the repository's name, its
counts, its technologies and the key; the PNG export carries it.

A day's work turns no limb. Each child's place is kept, a newcomer takes the fan's edge, and the
drawing keeps its scale and the trunk its place while the tree still fits. Hover a leaf and the tip
names its technology and role; hover a limb and it says what the limb is mostly made of.

On a touch screen, a tap reveals what a hover reveals — the name of the leaf, branch or twig
under the finger. A second tap on the same branch or twig focuses it, the way a click does with
a mouse. A tap on empty ground clears. The tip stays inside the drawing box on every side.

## In the windows already open

The drawing is not a place to go to. It stands in the windows that are already open and takes
nothing over: each keeps its own colours, type and habits, and the tree stands on whatever surface
is there, under the rows of a file list, past the code in an editor, below the output of a
terminal, beside a conversation, inside a comment.

It is there to be lived with, not read once: part backdrop, part map. The aim is that a developer
who sees it every day comes to know the shape of the code the way one knows a room, feels where a
change landed and how far it reaches before reading a diff, and notices when the structure stops
making sense. For a team, the same picture makes the effort that went into the code close to
something you can see.

Six windows here hold six repositories in six technologies, and no two trees are alike, because no
two code bases are.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/gallery/lineup-dark.png">
    <img src="docs/images/gallery/lineup-light.png" width="800" alt="Six application windows standing in a turned row, each partly in front of the one before it: a repository page of django/django, a file manager on sinatra/sinatra, a code editor in vuejs/core, a pull request on gin-gonic/gin, an assistant session about expressjs/express and a terminal in BurntSushi/ripgrep. Each keeps its own look and size and holds a different tree: Python, Ruby, TypeScript, Go, JavaScript and Rust.">
  </picture>
  <br>
  <sub>The windows are drawn for this page; the tree in each is the real drawing of the repository named in it, set there by the <a href="#embedding-the-drawing-under-another-interface">embed mode</a>. The changes shown in the pull request, the session and the terminal are made up for the picture. Of the hosts shown here, the pull request comment ships today, as the <a href="#the-tree-on-every-pull-request-github-action">Action</a>; the others show what the embed mode is for.</sub>
</p>

Each of the six windows is shown on its own under [Embedding the drawing under another interface](#in-a-host-window).

## Two zones: product and lab

`plugin/` is the product: what the marketplace ships (`source: ./plugin`), whole, to any project that installs it — stdlib Python and git only.
`lab/` is the laboratory, whose front door is the workbench: the viewer's box (the tree drawing with the file-tree panel) wrapped by toolbars of orthogonal arguments, one realm per toolbar, redrawing live as controls move.

```
python3 lab/workbench.py --repo <path>
```

See [lab/README.md](lab/README.md) for the lab's contract.

## Install

```
claude plugin marketplace add NivDvir/treespeak
claude plugin install treespeak@treespeak-marketplace
```

After a version bump in `plugin/.claude-plugin/plugin.json`:

```
claude plugin marketplace update treespeak-marketplace
claude plugin update treespeak@treespeak-marketplace
```

### Without Claude Code

The viewer is also a plain Python command, with no MCP server and no dependencies beyond `git`. It is on PyPI as `treespeak`, for Python 3.7 or newer:

```
uvx treespeak --repo <path> --port 8770
pip install treespeak
```

The command takes the flags of [the viewer run by hand](#run-the-viewer-by-hand). The MCP tools stay in the plugin.

### Windows

Claude Code on Windows runs with Git for Windows, whose bash runs the plugin's launcher. A Python 3.10 or newer must answer as `py`, `python` or `python3` for the MCP tools, since the `mcp` package needs it. The PNG export finds Chrome or Edge under Program Files or LocalAppData. The viewer is stopped with TerminateProcess. Windows support is built from the documentation and has not yet been run on a Windows machine.

## The tree on every pull request (GitHub Action)

`action.yml` at this repository's root draws the repository in a workflow and puts the tree on the
pull request as a comment, light and dark, refreshed on every push to the branch. Growth is measured
from where the branch left the default branch, so the outlines show what the pull request touches.

```yaml
name: treespeak
on: pull_request
permissions:
  contents: write        # the images are committed to the treespeak-images branch
  pull-requests: write   # the comment
jobs:
  tree:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0   # growth needs the history
      - uses: NivDvir/treespeak@main
```

On a push (say to `main`), the action publishes `latest/light.png` and `latest/dark.png` on the
`treespeak-images` branch instead, at fixed addresses a README can show:

```markdown
![tree](https://github.com/<owner>/<repo>/blob/treespeak-images/latest/light.png?raw=true#gh-light-mode-only)
![tree](https://github.com/<owner>/<repo>/blob/treespeak-images/latest/dark.png?raw=true#gh-dark-mode-only)
```

The images live on their own branch, which holds nothing else and can be deleted at any time; the
default branch is never written to. The commit is made through GitHub's API, so GitHub signs it and it
passes a rule that requires signed commits. A pull request from a fork gets a read-only token, so there the
images are only kept as the run's artifact. The runner needs Python 3.7 or newer and Chrome or
Chromium, both already on GitHub's `ubuntu-latest`.

| Input | Meaning |
|---|---|
| `mode` | `auto` (comment on a pull request, publish on a push), `comment`, `publish`, or `none` (only draw, keep the artifact). |
| `since` | `branch`, `tag`, `ref:<rev>`, a date, or `config`. Empty: `.treespeak.json` when it sets `since` or `start`, else `branch` on a pull request and `tag` otherwise. |
| `path` | The repository to draw; default `.`. |
| `width`, `height`, `scale` | As `--width`, `--height`, `--scale`; default `1600`, `1000`, `2`. |
| `padding` | Transparent margin kept around the tree in CSS pixels; default `40`, `-1` keeps the whole window. |
| `images-branch` | Where the images are committed; default `treespeak-images`. |
| `folder` | With `publish`, the folder on that branch; default `latest`. |
| `artifact` | Name of the run artifact holding the PNGs; default `treespeak`, empty for none. |
| `github-token` | Default the job's token. |

Outputs: `light`, `dark` (local paths), `light-url`, `dark-url`, `comment-url`.

## Run the viewer by hand

```
python3 plugin/server/tree_watch.py --repo <path> --port 8770
```

| Flag | Meaning |
|---|---|
| `--repo` | Repository to draw; defaults to the working directory. |
| `--port` | Port to listen on; overrides the config file. |
| `--start` | Growth start `YYYY-MM-DD HH:MM`; overrides the config file. |
| `--since` | Measure growth from a commit instead of a date: `branch`, `tag`, `ref:<rev>`, or a date; overrides `start` and the config file. |
| `--config` | Config file elsewhere than `<repo>/.treespeak.json`. |
| `--facts` | Print the facts JSON and exit, no server. |
| `--init` | Print the proposed `.treespeak.json` and the heavy directories as JSON and exit, no server. |
| `--static` | Print a self-contained snapshot page, data inlined and no live updates, and exit, no server. Redirect it to a file. |
| `--png` | Write the drawing to this PNG file through a headless Chrome and exit, no server left running. |
| `--width` | With `--png`: the window width in CSS pixels; default `1600`. |
| `--height` | With `--png`: the window height in CSS pixels; default `1000`. |
| `--scale` | With `--png`: the pixel ratio; default `2`, so the file is `width*scale` by `height*scale`. |
| `--theme` | With `--png`: `light` or `dark`; default the system's. |
| `--focus` | With `--png`: start focused on this directory. |

## The MCP tools

- `tree_start(repo, port, since)` — start the viewer, return its URL.
- `tree_status(repo)` — running or not, on which port, what it last drew; also sees a viewer a launcher or a hand-run command already started on the repo's configured port.
- `tree_stop(repo)` — stop the viewer this plugin started.
- `tree_snapshot(repo, facts, files, since, path, limit, depth)` — the facts alone, without a server; compact by default: each list cut to `limit` (20), directories to `depth` (2) levels, `path` narrows everything to one directory, `counts` says how many entries each list had before the cut; `limit=0, depth=0` gives everything.
- `tree_export(repo, path, width, height, scale, theme, focus)` — write the drawing to a PNG; by default `tree.png` under the repo's state dir, never into the repository.
- `tree_init(repo, write)` — propose a `.treespeak.json` (trunk, port, and `skip` for directories that are mostly data, generated or vendored), list those heavy directories, and give the `launch.json` recipe; `write=True` writes the file when none exists.

## Embedding the drawing under another interface

The drawing is meant to sit behind a list that already exists, a file browser or a repository
page. Open the page with `?bare=1` and it shows the canvas alone: no header, breadcrumb, counts,
cards, zoom buttons or file tree, and a transparent background, so only wood, leaves and marks
are drawn over whatever is underneath. Hover, click to focus, Escape and Tab still work. The same
query works on a `--static` page opened from a file.

| Query | Meaning |
|---|---|
| `bare=1` | The canvas alone, on a transparent background. |
| `specimen=1` | With `bare=1`: keep the folder callouts and the specimen bar (name, counts, technologies, key). The PNG export sets it. |
| `theme=light` or `theme=dark` | Force the theme; without it the page follows the system. |
| `focus=<directory>` | Start focused on that directory, as a click on it would. |
| `scale=<number>` | The pixel ratio of the PNG button's file; default the screen's. |
| `host=<origin>` | The one origin the bridge below talks to, e.g. `https://github.com`; without it the bridge is off. |

A page in a frame named by `host` talks to its parent with `postMessage`. Every message carries
`type: 'treespeak'`.

The parent sends:

- `{type: 'treespeak', action: 'hover', path}` lights the leaf or branch at `path`, as a mouse hover would.
- `{type: 'treespeak', action: 'clear'}` clears the hover.
- `{type: 'treespeak', action: 'focus', path}` focuses that directory.
- `{type: 'treespeak', action: 'export', format: 'png', scale}` asks for the canvas; the page answers the sender with `{type: 'treespeak', event: 'export', dataURL}`.

The page sends its parent:

- `{type: 'treespeak', event: 'hover', path, kind}` whenever the hover changes; `kind` is `'leaf'`, `'branch'`, `'twig'` or `null`.
- `{type: 'treespeak', event: 'focus', path}` whenever the focus changes.
- `{type: 'treespeak', event: 'ready', name, tracked}` once, after the first snapshot is drawn.

Without `host` the bridge is off: the page posts nothing, not even `ready`, and ignores every
message. With `host` it posts only to that origin and hears only messages from it, so another
website that frames the page learns nothing. `host=null` is for a host page opened from a file,
whose origin is `null`; it is the weakest setting, since any page with a `null` origin can talk to it.

To get a picture instead, the `PNG` button beside the zoom buttons downloads the canvas as
`<trunk name>.png`, on the page's background colour (transparent with `bare=1`). From the
command line, `--png <file>` writes the bare drawing and exits; for Claude, `tree_export` does the
same. Both need a Chrome or Chromium on the machine; none is bundled. They look for
`TREESPEAK_BROWSER` first, then Chrome or Chromium in `/Applications` on macOS, then
`google-chrome`, `google-chrome-stable`, `chromium` and `chromium-browser` on the PATH. Without one,
`--png` exits with status 2 and `tree_export` returns an error; the page's button still works.

Both draw a snapshot, not the live page. The live page keeps an event stream open, and
headless Chrome's virtual clock waits on any open fetch, so a screenshot of it would never be
taken; the export serves the snapshot page, without the stream, on a free loopback port for the
length of the shot. When a viewer already runs, `tree_export` draws what that viewer last served.
The window is passed to Chrome as `--window-size=W,H`: Chrome misreads the `WxH` form.

### In a host window

The same six hosts, one at a time.

<table>
  <tr><th colspan="2" align="left">Where you look</th></tr>
  <tr>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="docs/images/gallery/files-dark.png">
        <img src="docs/images/gallery/files-light.png" width="370" alt="A file manager listing sinatra/sinatra, a Ruby library, the tree beside the rows, one folder selected and its limb lit.">
      </picture>
      <br>
      <sub>A file manager. The selected row lights its limb.</sub>
    </td>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="docs/images/gallery/repo-dark.png">
        <img src="docs/images/gallery/repo-light.png" width="370" alt="A repository page for django/django, the dense crown of a deep Python framework standing beside the file list.">
      </picture>
      <br>
      <sub>A repository page. The tree stands beside the file list.</sub>
    </td>
  </tr>
  <tr><th colspan="2" align="left">Where you write</th></tr>
  <tr>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="docs/images/gallery/editor-dark.png">
        <img src="docs/images/gallery/editor-light.png" width="370" alt="A code editor with a TypeScript file of vuejs/core open, the blue TypeScript crown in the side of the pane the code leaves empty.">
      </picture>
      <br>
      <sub>An editor. The tree keeps to the side the code leaves empty.</sub>
    </td>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="docs/images/gallery/terminal-dark.png">
        <img src="docs/images/gallery/terminal-light.png" width="370" alt="A terminal in BurntSushi/ripgrep after a test run, the rust-coloured tree in the space the output leaves.">
      </picture>
      <br>
      <sub>A terminal. The tree takes the space the output leaves.</sub>
    </td>
  </tr>
  <tr><th colspan="2" align="left">Where you talk</th></tr>
  <tr>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="docs/images/gallery/session-dark.png">
        <img src="docs/images/gallery/session-light.png" width="370" alt="An assistant session about expressjs/express, the yellow JavaScript tree beside the conversation.">
      </picture>
      <br>
      <sub>An assistant session. The tree of the repository being talked about.</sub>
    </td>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="docs/images/gallery/pull-dark.png">
        <img src="docs/images/gallery/pull-light.png" width="370" alt="A pull request on gin-gonic/gin with a comment that holds the tree, a Go tree outlined where the branch changed it.">
      </picture>
      <br>
      <sub>A pull request. This one ships: the Action posts the tree as a comment.</sub>
    </td>
  </tr>
</table>

## `.treespeak.json` at a repository's root

A repository configured before Treespeak keeps its `.growing-tree.json`: it is still read when `.treespeak.json` is absent.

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

A worked example, for a repo with an Angular front end, a Swift back end and a corpus:

```json
{ "start": "2026-09-05 17:40", "port": 8770, "trunk": "reticle-access",
  "skip": ["angular/node_modules/", "swift/.build/", "angular/dist/", "angular/.angular/", "data/"],
  "keep": ["data/*/baseline/*"],
  "kinds": {
    "generated": {"names": ["package-lock.json", "Package.resolved"], "suffixes": [".lock", ".min.js", ".min.css"], "segments": ["dist", ".angular"]},
    "vendored":  {"prefixes": [".vale/styles/ai-tells/", ".vale/styles/ai-tells-commits/", "angular/tools/"]},
    "data":      {"prefixes": ["corpus/", "data/", "tests/fixtures/"], "suffixes": [".png", ".jpg", ".pdf"]} },
  "leaf_cap": 24, "warn_lines": 400, "max_read": 2097152 }
```

## The viewer as a project's preview server

A project that wants the tree in its Browser pane adds to its `.claude/launch.json`:

```json
{ "version": "0.0.1", "configurations": [
  { "name": "tree", "runtimeExecutable": "/Users/<you>/.treespeak/bin/treespeak",
    "runtimeArgs": ["--repo", "/path/to/the/project", "--port", "8770"],
    "port": 8770 } ] }
```

`~/.treespeak/bin/treespeak` (`treespeak.cmd` on Windows) is a one-line launcher the MCP server rewrites every time it starts, so it always points at the installed plugin and survives version bumps; write the home directory out in full. `tree_init` returns this recipe filled in.

## State on disk

```
~/.treespeak/venv/                 the mcp dependency, bootstrapped on first run
~/.treespeak/bootstrap.log         what that bootstrap printed
~/.treespeak/bin/treespeak          the launcher shim, rewritten at every MCP server start
~/.treespeak/<repo-id>/start       the growth start date, written once
~/.treespeak/<repo-id>/viewer.pid  the running viewer, its port and its log
~/.treespeak/<repo-id>/viewer.port
~/.treespeak/<repo-id>/viewer.log
```

An existing `~/.the-growing-tree` is moved to `~/.treespeak` on first run, venv and start dates with it.

`<repo-id>` is the repository's folder name plus a hash of its real path, so two checkouts
of one project keep separate state.

## Design record

- [docs/surveys/tree_survey_2026-09-06.md](docs/surveys/tree_survey_2026-09-06.md)
- [docs/surveys/tree_survey_academic_2026-09-06.md](docs/surveys/tree_survey_academic_2026-09-06.md)
- [docs/surveys/botany_survey_2026-09-07.md](docs/surveys/botany_survey_2026-09-07.md)

The drawing itself — layout, colours, geometry, interaction — changes only on the owner's word.

## License

Treespeak is source-available under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). It may be used, changed and shared for any noncommercial purpose: personal use, study, research, and use by charities, schools and other noncommercial organizations. Commercial use needs a separate license from the copyright holder; ask through [github.com/NivDvir](https://github.com/NivDvir).

The getreticle mark and name in the corner of the drawing belong to Niv Dvir. This license grants no right to use them apart from the drawing they come with.
