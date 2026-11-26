# Backdrop prototype

Treespeak's drawing as the window backdrop of the Claude desktop app (Code tab, local sessions), as a mod.

- `svg_ctx.js` is a recording `CanvasRenderingContext2D`. It turns the product's own `drawBase` calls into SVG, so the page is never changed.
- `capture.py` loads the page in headless Chromium, records the drawing, fits it under the 131,072 character limit, counted as the escaped string the app receives (quotes count twice) and reports how far the SVG is from the canvas. Tiers: shorter numbers first, then it drops the thinnest strokes.
- `mod/` is the mod. It reads `mod/scene.svg` and redraws it every 30 seconds.

Try it:

    python3 lab/backdrop/capture.py . --install lab/backdrop/mod/scene.svg
    claude --plugin-dir lab/backdrop/mod

Limits: the scene is baked for dark mode, and a mod cannot run the page's JavaScript, so a fresh scene needs a fresh capture run.
