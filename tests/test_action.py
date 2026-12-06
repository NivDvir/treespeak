import json, os, subprocess, sys, zlib
from pathlib import Path

import pytest

ACTION = Path(__file__).resolve().parents[1] / "action"
sys.path.insert(0, str(ACTION))
import treespeak_action as ta

CHROMIUM = os.environ.get("TREESPEAK_CHROMIUM") or "/opt/pw-browsers/chromium"
needs_chromium = pytest.mark.skipif(not os.access(CHROMIUM, os.X_OK), reason="no Chromium at " + CHROMIUM)

def blank(w, h):
    return [bytearray(w * 4) for _ in range(h)]

def test_trim_keeps_the_ink_and_pads_with_transparency(tmp_path):
    rows = blank(20, 10)
    rows[3][5 * 4:5 * 4 + 4] = b"\x10\x20\x30\xff"
    rows[6][12 * 4:12 * 4 + 4] = b"\x40\x50\x60\x80"
    path = tmp_path / "t.png"
    ta.write_png(path, 20, 10, rows)
    ta.trim(path, 2)
    w, h, out = ta.read_png(path)
    assert (w, h) == (8 + 4, 4 + 4)
    assert bytes(out[2][2 * 4:2 * 4 + 4]) == b"\x10\x20\x30\xff"
    assert bytes(out[5][9 * 4:9 * 4 + 4]) == b"\x40\x50\x60\x80"
    assert sum(a for r in out for a in r[3::4]) == 0xff + 0x80

def test_read_png_undoes_every_filter(tmp_path):
    w, h = 3, 5
    pixels = [bytes((x * 40 + y, y * 30, (x + y) * 20, 200 + x)) for y in range(h) for x in range(w)]
    lines = [b"".join(pixels[y * w:(y + 1) * w]) for y in range(h)]
    def filtered(kind, line, prev):
        out = bytearray()
        for i, v in enumerate(line):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            if kind == 0: pred = 0
            elif kind == 1: pred = a
            elif kind == 2: pred = b
            elif kind == 3: pred = (a + b) >> 1
            else:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else b if pb <= pc else c
            out.append((v - pred) & 255)
        return bytes([kind]) + bytes(out)
    raw, prev = b"", bytes(w * 4)
    for y, line in enumerate(lines):
        raw += filtered(y % 5, line, prev)
        prev = line
    def chunk(kind, body):
        return len(body).to_bytes(4, "big") + kind + body + (zlib.crc32(kind + body) & 0xFFFFFFFF).to_bytes(4, "big")
    head = w.to_bytes(4, "big") + h.to_bytes(4, "big") + bytes([8, 6, 0, 0, 0])
    path = tmp_path / "f.png"
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    assert [bytes(r) for r in ta.read_png(path)[2]] == lines

def test_since_follows_the_config_then_the_event(tmp_path):
    assert ta.choose_since(str(tmp_path), "pull_request", "") == "branch"
    assert ta.choose_since(str(tmp_path), "push", "") == "tag"
    assert ta.choose_since(str(tmp_path), "pull_request", "ref:v1") == "ref:v1"
    assert ta.choose_since(str(tmp_path), "pull_request", "config") is None
    (tmp_path / ".treespeak.json").write_text(json.dumps({"start": "2026-01-01 00:00"}))
    assert ta.choose_since(str(tmp_path), "pull_request", "") is None

def test_stats_line_reads_the_facts_summary():
    fx = {"summary": {"tracked": 1203, "authored_lines": 5000, "authored_lines_at_start": 4800, "changed": 7}}
    assert ta.stats_line(fx) == "**1,203 files · 5,000 written lines (+200) · 7 changed**"
    assert ta.stats_line({}) == ""

def test_comment_carries_the_marker_and_both_themes():
    body = ta.comment_body({"light": "L", "dark": "D"}, "Since x.", "**s**", "R")
    assert body.startswith(ta.MARKER)
    assert "L#gh-light-mode-only" in body and "D#gh-dark-mode-only" in body and "(R)" in body

@needs_chromium
def test_mode_none_draws_both_themes_trimmed(make_repo, tmp_path, monkeypatch):
    repo = make_repo("sapling")
    repo.write("src/app.py", "line\n" * 12)
    repo.write("src/web/index.ts", "line\n" * 30)
    repo.commit("planted", "2026-09-01 10:00")
    out = tmp_path / "out"
    env = dict(os.environ, TS_MODE="none", TS_REPO=str(repo.path), TS_OUT=str(out), TS_WIDTH="640",
               TS_HEIGHT="400", TS_SCALE="1", TS_PAD="10", GITHUB_EVENT_NAME="push",
               TREESPEAK_BROWSER=CHROMIUM, GITHUB_OUTPUT=str(tmp_path / "gh_out"))
    done = subprocess.run([sys.executable, str(ACTION / "treespeak_action.py")], env=env, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    # the export carries the specimen bar across the whole width (1.0.0), so the trim cuts the sky above the crown and
    # leaves exactly the pad of transparency on every side of the ink
    for theme in ("light", "dark"):
        w, h, rows = ta.read_png(out / ("treespeak-%s.png" % theme))
        assert w <= 640 + 20 and h < 400
        inked = [y for y, r in enumerate(rows) if any(r[3::4])]
        cols = [x for x in range(w) if any(rows[y][x * 4 + 3] for y in inked)]
        assert inked and (inked[0], h - 1 - inked[-1]) == (10, 10), (inked[:1], inked[-1:], h)
        assert (cols[0], w - 1 - cols[-1]) == (10, 10), (cols[:1], cols[-1:], w)
    outputs = (tmp_path / "gh_out").read_text()
    assert "light=" in outputs and "dark=" in outputs

FULL_FACTS = {
    "summary": {"tracked": 10},
    "fat_files": [{"p": "a/big.py", "ln": 1203}, {"p": "b.py", "ln": 900}, {"p": "c.py", "ln": 500},
                  {"p": "d.py", "ln": 450}],
    "hotspots": [{"p": "a/big.py", "ch": 9, "ln": 1203}, {"p": "cold.py", "ch": 4, "ln": 80}],
    "grown_since_start": [{"p": "a/big.py", "ln": 1203}],
    "new_since_start": [],
    "fat_dirs": [{"p": "a", "files": 30}],
}

def test_shape_lines_reads_fat_files_touched_hotspots_and_fat_dirs():
    lines = ta.shape_lines(FULL_FACTS).splitlines()
    assert lines == ["- 4 files over the warn line: `a/big.py` (1,203 lines), `b.py` (900 lines), `c.py` (500 lines)",
                     "- Hotspots this change grew: `a/big.py`",
                     "- Fat directories: `a/` (30 files)"]
    body = ta.comment_body({"light": "L", "dark": "D"}, "Since x.", "**s**", "R", ta.shape_lines(FULL_FACTS))
    assert body.index("**s**") < body.index("- 4 files") < body.index("Directories are branches")

def test_shape_lines_is_empty_for_empty_facts():
    assert ta.shape_lines({}) == ""
    empty = {"summary": {}, "fat_files": [], "hotspots": [], "grown_since_start": [], "new_since_start": [], "fat_dirs": []}
    assert ta.shape_lines(empty) == ""
    assert "\n\n\n" not in ta.comment_body({"light": "L", "dark": "D"}, "Since x.", "**s**", "R", "")

def test_shape_lines_omits_a_bullet_whose_data_is_missing():
    no_change = {k: v for k, v in FULL_FACTS.items() if k not in ("grown_since_start", "new_since_start")}
    assert ta.shape_lines(no_change).splitlines() == ta.shape_lines(FULL_FACTS).splitlines()[::2]
    only_dirs = {"fat_dirs": [{"p": "x"}], "hotspots": "garbage"}
    assert ta.shape_lines(only_dirs) == "- Fat directories: `x/`"
