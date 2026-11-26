# Treespeak

Treespeak draws a git repository as a growing plant. Directories are branches and files are
leaves, sized by their written lines. Each leaf wears its technology's brand colours, so an
Angular app reads as a red tree with a blue Python limb before any name is read. A leaf's outline
is its git state, and growth is measured from a date, a tag, or where the branch left the
default branch.

Install it in Claude Code:

```
/plugin install treespeak --marketplace NivDvir/treespeak
```

The plugin gives Claude one skill and six MCP tools:

- `tree_start` starts the live viewer on `127.0.0.1` and returns its URL.
- `tree_status` says whether a viewer runs for a repository.
- `tree_stop` stops a viewer this plugin started.
- `tree_snapshot` reads the facts behind the drawing straight from git: fat files, thin or fat
  directories, hotspots, and growth since the start. It writes nothing.
- `tree_init` proposes a `.treespeak.json` for the repository. It writes the file only when asked,
  and never overwrites one.
- `tree_export` writes the drawing to a PNG through a headless Chrome on the machine. By default
  the file goes under `~/.treespeak/`, never into the repository.

## Example prompts

- "Show me this repository as a tree."
- "Which files are the fattest here, and where are the hotspots?"
- "What grew on this branch since it left main?"
- "Export the tree of this repository as a PNG."

## What it runs, writes and sends

- **Runs:** `git` on the repository you name, a local Python MCP server, and, for a PNG only, the
  Chrome or Chromium already on the machine. It bundles no browser.
- **Installs:** on its first start, the launcher (`server/mcp_launch.sh`) creates a Python virtual
  environment at `~/.treespeak/venv` and installs `mcp==1.27.0` from PyPI into it. That is the
  only download, and the plugin's only dependency.
- **Writes:** per-repository state (start date, process id, port, log) under `~/.treespeak/`, a
  launcher at `~/.treespeak/bin/treespeak`, a PNG where `tree_export` is told to put it, and a
  `.treespeak.json` only when `tree_init` is asked to write one.
- **Sends:** nothing. The viewer listens on `127.0.0.1` only. Treespeak has no telemetry, contacts
  no server of its own, and reads no conversation content.

## Requirements and troubleshooting

Python 3.10 or newer as `python3`, `python3.10` to `python3.14`, `python` or `py -3` for the MCP tools
(the `mcp` package needs it; the viewer run by hand needs only 3.7), and `git`. If the MCP tools do not appear,
read `~/.treespeak/bootstrap.log`; deleting `~/.treespeak/venv` makes the next start rebuild it.
If `tree_export` reports no browser, install Chrome or Chromium, or set `TREESPEAK_BROWSER` to
one. Problems and questions: https://github.com/NivDvir/treespeak/issues

## License

PolyForm Noncommercial 1.0.0 (`LICENSE.md`). Commercial use needs a separate license from Niv Dvir.
