# Backdrop prototype

Treespeak's drawing as the window backdrop of the Claude desktop app (Code tab, local sessions), as a mod.

- `svg_ctx.js` is a recording `CanvasRenderingContext2D`. It turns the product's own `drawBase` calls into a draw list and SVG, so the page is never changed. A draw under a rotation keeps its transform, because Chromium rasterises a thin stroke under a rotation heavier than the same stroke in device coordinates.
- `capture.py` loads the page in headless Chromium, records the drawing and packs it without loss: one class per style in a single `<style>`, single-quoted attributes, a fill and the stroke of the same path in one element, relative path data, rotated draws inside their own transform groups. The limit is 131,072 characters, counted as the escaped string the app receives (quotes count twice). A scene over 90,000 (`--budget`) is split into contiguous runs in paint order, `scene-1.svg`, `scene-2.svg`, ..., each a full SVG with the same viewBox; a path too long for any layer is cut at its subpath starts. It reports how far the packed layers, composited in order, are from the canvas, on alpha alone and on alpha or premultiplied colour. Layers drawn with `--center` each carry the dimming, so where two layers overlap they are not exactly one dimmed group.
- `mod/` is the mod. It reads `mod/scene.svg` and redraws it every 30 seconds.

Try it:

    python3 lab/backdrop/capture.py . --install lab/backdrop/mod/scene.svg
    claude --plugin-dir lab/backdrop/mod

Limits: the scene is baked for the light look, and a mod cannot run the page's JavaScript, so a fresh scene needs a fresh capture run.

Measured in the desktop app (2026-11-27, Claude Code 2.1.331), with a probe the mod draws while a file `mod/probe` exists:

- One `Svg` as the whole answer draws, at device resolution (0.5-unit hairlines stay apart).
- Two `Svg`s in one answer, in a `Box` with an absolute `Box`, in a `Box` in flow, or as a bare fragment, draw nothing, with no reason shown in a `CLAUDE_CODE_PLUGIN_DIRS` session; `claude plugin test` accepts all of them, so only the app tells. Layers are out: a repository whose packed scene exceeds 131,072 escaped characters has no full-fidelity backdrop.
- The packed scene draws: classes in `<style>` and hyphenated ids are accepted. This repository at 0.9.0 (`--light --center 0.9 --budget 131072`): 112,421 escaped characters, 0.96% of inked pixels differ from the canvas on alpha or colour, no path dropped (0.8.0 was 86,487 escaped characters, 0.81%).
- A split pane does not ask for a backdrop; a session shown full-size does.

Measured at 1.0.0 (2026-12-06, headless, not yet in the app): the page now paints organs from `Path2D` objects and lights the bark with gradients, so the recorder carries a `SvgPath` that `capture.py` swaps in for `Path2D`, and flattens a gradient to its middle stop. This repository, light: 240,000 escaped characters in three layers, 3.3% of inked pixels differ on alpha or colour (the flattened bark). It no longer fits one `Svg`. `--lean` drops the lines inside an organ and the halo round an untouched one: 184,000, still over. `--focus <directory>` draws one directory: `plugin` is 18,000 at 2.1%, `lab` with `--lean` 103,000 at 10%.
