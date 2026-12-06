import json, pathlib, re, sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lab"))
import channels, gate_d, gate_f, ladder

# ---------------------------------------------------------------- gate C

def test_a_unique_key_leaves_no_conditional_entropy_and_a_blind_one_leaves_it_all():
    pairs = [((i,), i % 4) for i in range(40)]
    assert channels.cond_entropy(pairs) == 0.0
    blind = [((0,), i % 4) for i in range(40)]
    assert abs(channels.cond_entropy(blind) - 2.0) < 1e-9

def test_conditional_entropy_is_the_share_weighted_mean_of_the_groups():
    pairs = [("a", 0), ("a", 1), ("b", 0), ("b", 0)]
    assert abs(channels.cond_entropy(pairs) - 0.5) < 1e-9

# ---------------------------------------------------------------- the ladder

@pytest.mark.parametrize("one,two,want", [
    ((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485), 2.0425),
    ((50.0, 0.0, 0.0), (50.0, -1.0, 2.0), 2.3669),
    ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
])
def test_ciede2000_matches_the_published_reference_pairs(one, two, want):
    assert abs(ladder.de2000(one, two) - want) < 1e-3

def test_oklab_round_trips_and_grey_has_no_chroma():
    for h in ("#2f9e5f", "#c7cbd1", "#4a4d55", "#ffffff", "#000000"):
        L, C, hue = ladder.oklch(ladder.parse_hex(h))
        back = ladder.from_oklch(L, C, hue)
        assert back is not None and ladder.to_hex(back) == h
    assert ladder.oklch(ladder.parse_hex("#808080"))[1] < 1e-6

def test_the_ladder_keeps_lightness_and_climbs_in_chroma_inside_the_gamut():
    ladders, toks = ladder.build(4)
    for theme, rungs in ladders.items():
        L0 = ladder.oklch(ladder.parse_hex(toks[theme]["frozen"]))[0]
        assert [r["step"] for r in rungs] == [0, 1, 2, 3]
        assert rungs[0]["C"] == 0.0
        assert all(b["C"] > a["C"] for a, b in zip(rungs, rungs[1:]))
        for r in rungs:
            L, C, _ = ladder.oklch(ladder.parse_hex(r["hex"]))
            assert abs(L - L0) < 0.02, (theme, r)
        assert len(ladder.spacing(rungs)) == 3

def test_the_tokens_come_from_the_product_page():
    toks = ladder.tokens()
    assert set(toks) == {"light", "dark"}
    for t in toks.values():
        assert re.fullmatch(r"#[0-9a-f]{6}", t["frozen"]) and re.fullmatch(r"#[0-9a-f]{6}", t["added"])
    with pytest.raises(SystemExit):
        ladder.tokens(":root{--bg:#fff}\n")

def test_the_bark_reads_each_brand_from_the_badge_registry():
    found = ladder.brands()
    assert found["Python"].lower() == "#3776ab" and found["C++"].lower() == "#00599c"
    assert found["C/C++"].lower() == "#5c8dbc" and found["R"].lower() == "#276dc3" and found["C#"].lower() == "#68217a"
    assert all(k in found for k in ladder.MAJOR)
    with pytest.raises(SystemExit):
        ladder.brands("const BRAND={Python:'#3776AB'};")

# ---------------------------------------------------------------- gate D

@pytest.mark.parametrize("path,hit", [
    ("tests/test_a.py", True), ("src/a_test.go", True), ("spec/a_spec.rb", True),
    ("src/__tests__/a.js", True), ("src/a.test.ts", True), ("src/FooTest.java", True),
    ("Foo.Tests/BarTests.cs", True), ("src/FooTest.php", True), ("src/tests.rs", True),
    ("src/a.py", False), ("src/testing_tools.py", False), ("contest/a.go", False),
    ("docs/latest.md", False), ("src/attestation.go", False),
])
def test_the_test_convention_rule(path, hit):
    assert gate_d.is_test(path) is hit

@pytest.mark.parametrize("path,hit", [
    (".github/workflows/ci.yml", True), (".github/workflows/ci.yaml", True),
    (".gitlab-ci.yml", True), (".travis.yml", True), (".circleci/config.yml", True),
    ("azure-pipelines.yml", True), ("ci/Jenkinsfile", True), (".drone.yml", True),
    (".buildkite/pipeline.yml", True), (".teamcity/settings.kts", True),
    (".github/dependabot.yml", False), (".github/ISSUE_TEMPLATE/bug.md", False),
    ("docs/.travis.yml.example", False), ("Makefile", False),
])
def test_the_ci_file_rule(path, hit):
    assert gate_d.is_ci(path) is hit

def test_markers_count_absence_and_a_quiet_bin():
    files = [{"p": "src/a.py"}, {"p": "tests/test_a.py"}, {"p": ".github/workflows/ci.yml"}]
    assert gate_d.markers(files, 0) == []
    assert gate_d.markers(files, 3) == ["gone quiet"]
    assert gate_d.markers([{"p": "src/a.py"}], 3) == ["no tests", "no CI", "gone quiet"]

# ---------------------------------------------------------------- gate F′

def grove():
    files = []
    for d in ("src", "lib", "docs"):
        for k in range(4):
            files.append({"p": "%s/f%d.py" % (d, k), "s": "F" if k else "M", "t": 0, "n": 1, "m": "",
                          "mt": 100 + k, "ln": 10 * (len(d) + k), "ln0": 5 * k, "ch": k, "kind": "authored"})
    return {"generated": 1, "start": 0, "tracked": 12, "start_tracked": 12, "changed": 3,
            "files": files, "name": "grove", "cfg": {"leaf_cap": 24, "warn_lines": 400}}

def test_the_scramble_keeps_every_part_and_moves_it_to_another_branch():
    snap = grove()
    twin = gate_f.scramble(snap, 7)
    assert [f["p"] for f in twin["files"]] == [f["p"] for f in snap["files"]]
    key = lambda f: tuple(f.get(k) for k in gate_f.SUBSTANCE)
    assert sorted(map(key, twin["files"])) == sorted(map(key, snap["files"]))
    assert sum(f["ln"] for f in twin["files"]) == sum(f["ln"] for f in snap["files"])
    assert twin["moved"] >= 0.9
    assert [f["ln"] for f in twin["files"]] != [f["ln"] for f in snap["files"]]
    assert snap["files"][0]["ln"] == 30  # the original is untouched

def test_the_scramble_is_seeded():
    snap = grove()
    assert gate_f.scramble(snap, 7)["files"] == gate_f.scramble(snap, 7)["files"]
    assert gate_f.scramble(snap, 7)["files"] != gate_f.scramble(snap, 8)["files"]

def test_the_plan_is_seeded_and_balanced():
    own, other = grove(), dict(grove(), name="other")
    rows = gate_f.plan(own, other, 6)
    assert len(rows) == 12
    assert sum(1 for r in rows if r["kind"] == "own") == 6
    assert len({r["seed"] for r in rows}) == 12
    assert [r["true"] for r in rows] == [r["true"] for r in gate_f.plan(own, other, 6)]

def test_scoring_a_dry_file_is_void(tmp_path, capsys):
    rows = [{"kind": k, "right": True, "ms": 500} for k in ("own", "unfamiliar") for _ in range(6)]
    path = tmp_path / "answers.json"
    path.write_text(json.dumps({"dry": True, "answers": rows}), encoding="utf-8")
    gate_f.score(path)
    assert "VOID" in capsys.readouterr().out

def test_scoring_needs_both_halves(tmp_path, capsys):
    def sat(own_right, other_right, own_ms, other_ms):
        rows = ([{"kind": "own", "right": i < own_right, "ms": own_ms} for i in range(6)]
                + [{"kind": "unfamiliar", "right": i < other_right, "ms": other_ms} for i in range(6)])
        path = tmp_path / "a.json"
        path.write_text(json.dumps({"dry": False, "answers": rows}), encoding="utf-8")
        gate_f.score(path)
        return capsys.readouterr().out.splitlines()[-1]
    assert "PASS" in sat(6, 3, 400, 900)
    assert "FAIL" in sat(6, 6, 400, 900)
    assert "FAIL" in sat(4, 3, 400, 900)
    assert "FAIL" in sat(6, 3, 900, 400)

# ---------------------------------------------------------------- gate E, the registry

def test_the_eight_blades_are_registered_and_drawn():
    registry = (ROOT / "lab" / "workbench" / "registry.js").read_text(encoding="utf-8")
    apply = (ROOT / "lab" / "workbench" / "apply.js").read_text(encoding="utf-8")
    import gate_e
    for name in gate_e.BLADES:
        assert "'%s'" % name in registry
        assert re.search(r"^ %s:\(b,len,hw,px,py(,g)?\)=>" % name, apply, re.M), name
    for blade in re.findall(r":'([a-z]+)'", apply.split("WB.LANG_BLADE=")[1].split(";")[0]):
        assert blade in gate_e.BLADES
