# Canonical Technobotanical Drawing Methodology Specification

> [!IMPORTANT]
> **Normative Completeness Guarantee:** Every visual object, coordinate transformation, parametric Bézier contour, chromatic token, layout angle, z-order rule, and diagnostic mark in this specification is defined as a **pure deterministic function** of a Git repository's state. Two independent implementations executing these equations on the same repository snapshot will produce identical visual structures with zero open design decisions.

---

## 0. Strategic Calibration & Visual Convergence Record

### 0.1 Shifting the Fusion Midpoint
Earlier iterations of the botanical-code synthesis oscillated between two extremes:
- **Pure Icon Stickers (`0.5.13`):** Upright $1{:}1$ badges detached from branch angles, causing severe shoot crowding and losing organic continuity.
- **Pure Botanical Lenses (`0.5.14`–`0.9.4`):** Symmetric quadratic ovals ($W/L \in [0.22, 0.42]$) where desktop file archetypes and most programming language silhouettes dissolved into generic leaves, especially at whole-canopy scale ($8\text{–}14\text{ px}$).

This methodology establishes the **Canonical Technobotanical Midpoint**—shifted deliberately past $50/50$ toward **universal desktop environment file/folder icons** and **programming language brand emblems**, while remaining $100\%$ organically grown, shoot-oriented, and governed by botanical vascular laws:

1. **Priority 1 — Instant Dual-World Recognition ($< 300\text{ ms}$):**
   - The basal $56\%$ of each foliar organ forms an **undistorted structured icon tablet** ($W/L \in [0.65, 0.82]$, giving an approximate $1{:}1$ icon zone over $u \in [0, 0.56L]$) bearing unmistakable desktop/code geometry: **45° dog-eared lined document sheets** (`folio`), **window-barred `>_` terminal cards** (`console`), **rounded IDE code tiles** (`codex`), **3-facet isometric hexagons** (`hexblade`), **5-tooth mechanical gear collars** (`cogblade`), **S-cleft dual-serpent blades** (`serpent`), **tabbed `{}`/Docker/lock config cards** (`bract`), **database-ribbed / grid sheets** (`datasheet`), and **framed mountain-and-sun media cards** (`media`).
   - The distal $44\%$ ($u \in [0.56L, L]$) sweeps with $C^1$ Bézier continuity into an **acuminate botanical leaf apex**, joined at $(0,0)$ by a sap-carrying **petiole** and **calyx**, growing tangentially off curved, cylindrical **living bark limbs** marked at major subtrees by **desktop-folder landmark callouts**.
2. **Priority 2 — Undeniable Practical Utility (Zero-Hover Architectural & Diff Comprehension):**
   - **Scale & Monolith Detection:** Pipe-model limb girth ($\Delta = 2$) and $\sqrt{\text{lines}}$ organ length expose monoliths immediately, reinforced by a single offset hypertrophy hull in the organ's own dark tone (`> warn_lines`) and an amber dashed churn hull (`hotspot`).
   - **End-to-End PR / Diff Traceability:** Continuous **vascular phloem sap conduits** trace `Added` (emerald), `Modified` (amber), and `Moved` (sapphire) counts from the trunk root right up to the active shoots, terminating in a **Botanical Calyx Cup** cradling each active leaf while dormant code recedes into calm matte herbarium pigment.
   - **Role & Hygiene Visibility:** Source (`solid`), Interface/Header (`blueprint wireframe lower chamber`), Test (`forward-swept serrations + right-side-up ✓`), and Deleted (`dashed-petiole hollow vascular skeleton`) states are legible without tooltips.
3. **Priority 3 — Curiosity & Shareable Craft:**
   - Designed simultaneously for **1x README / PR-comment impact** (via a museum-grade **Canonical Herbarium Specimen Bar** and exterior-sector folder callouts) and **4x zoom inspection** (stepped code-indentation veinlets, paper-crease shadows, traffic-light terminal dots, crystalline gem facets).

### 0.2 Visual Specimen Plates
The plates this section showed were rendered on another machine and are not kept in the repository; `tree_watch.py --png` draws the same specimens from any repository.

### 0.3 Summary of Iterative Observation Cycles
Four closed-loop render-and-observe cycles were executed to eliminate visual defects prior to locking the equations below:
- **Cycle 1 $\to$ Cycle 2:** Observed upside-down `RST` labels on left-pointing `folio` leaves due to double $y$-inversion; observed "flagpole" bare trunks on deep single-child namespace chains (`apps/web/src`); observed chromatic clash when green active strokes touched red shields and red monolith rings; observed folder pills bunching in the trunk crotch. Introduced universal `alignAxialText`, pass-through namespace internode compression, separated **Botanical Calyx Cups**, and the **Canonical Specimen Bar**.
- **Cycle 2 $\to$ Cycle 3:** Observed flipped `✓` test checkmarks on left-pointing `JS` test leaves; observed floating hotspot dashes looking like stray specks; observed lopsided 1-manifest roots on `express`; observed dark-theme `console` leaves blending into `#0E1116` canvas; observed narrow central cones when 1-file config directories consumed equal $\sqrt{1+\text{breadth}}$ fan sectors. Introduced co-leader fan symmetrization, log-line weighted sectors, unified **Bi-Color Hazard Hulls**, symmetric root buttresses, lifted dark-console tokens, and the framed mountain-and-sun `media` morphotype.
- **Cycle 3 $\to$ Cycle 4 (Converged):** Observed `[📁 fixtures 0]` stealing a callout slot on `react` due to non-authored files (`ln = 0`), and `[📁 packages 558k]` landing inside dense foliage. Added minimum authored-line threshold for landmark callouts and outer-crown-envelope candidate offsets.

---

## 1. Repository Input Extraction & Deterministic Normalization

### 1.1 Input Snapshot Schema
Given a path to a Git repository root, the extractor produces a normalized JSON snapshot `SNAP`:

```json
{
  "name": "owner/repo-or-folder",
  "generated": 1791477641,
  "start": 1788885641,
  "tracked": 239,
  "start_tracked": 236,
  "changed": 12,
  "cfg": { "leaf_cap": 24, "warn_lines": 400 },
  "files": [
    {
      "p": "src/flask/app.py",
      "s": "M",
      "ln": 1628,
      "ln0": 1530,
      "nw": 0,
      "ch": 14,
      "kind": "authored"
    }
  ]
}
```

### 1.2 Extraction Rules
1. **Excluded Paths (`skip`):** Exclude `.git/` and any path containing a segment in:
   `{"node_modules", "dist", "build", ".build", ".angular", "target", "venv", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache"}` unless matched by user `keep` globs.
2. **File Origin Kind (`kind`):** Evaluated in order:
   - `generated`: exact names `{"package-lock.json", "Package.resolved", "yarn.lock", "pnpm-lock.yaml", "Cargo.lock", "poetry.lock", "uv.lock", "Gemfile.lock"}`, suffixes `{".lock", ".min.js", ".min.css", ".map"}`, or segments `{"dist", ".angular"}`.
   - `vendored`: segments `{"vendor", "third_party"}`.
   - `data`: suffixes `{".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".ico"}` or prefixes `{"tests/fixtures/", "fixtures/"}`.
   - `authored`: all remaining files.
3. **Line Count (`ln` and Baseline `ln0`):**
   - Read up to `max_read = 2,097,152` bytes. If empty or if any NUL byte `\x00` occurs within the first `8192` bytes (binary file), `ln = 0`. Otherwise `ln = count('\n') + (0 if ends_with('\n') else 1)`.
   - Resolve baseline commit $C_0$ from `since` (`merge-base` with default branch, nearest tag, explicit ref, or last commit before `start`). Compute `ln0` from `git cat-file --batch` at $C_0$. Set `nw = 1` iff `s != 'D'` and path was absent in $C_0$.
4. **Git State (`s`) & Churn (`ch`):**
   - Working-tree status overrides history: untracked `??` $\to$ `'U'`, deleted $\to$ `'D'`, renamed $\to$ `'R'`, added $\to$ `'A'`, modified $\to$ `'M'`.
   - Clean tracked files take their most recent status letter in `git log C0..HEAD --name-status`, or `'F'` (frozen/dormant) if untouched since $C_0$. Files deleted in `C0..HEAD` and absent from working tree enter with `s = 'D'`, `ln = ln0`.
   - `ch` = number of commits touching path `p` in `C0..HEAD`.
   - **Active Growth Flag:** An authored file is **active** iff:
     $$\text{grow}(f) = (f.\text{ln} > f.\text{ln0}) \lor (f.\text{ln0} = 0) \lor (f.\text{nw} = 1), \qquad \text{active}(f) = \text{grow}(f) \lor (f.s \notin \{\text{'F'}, \text{'D'}\})$$
     Its effective semantic state key is $s_{\text{eff}}(f) = \text{'A'}$ if $\text{grow}(f)$ else $f.s$.
5. **Hotspot Selection:** Among authored files with $f.\text{ch} \ge 2$, sort descending by $f.\text{ch} \times f.\text{ln}$ (ties broken lexicographically by `f.p`). Mark the top $K_{\text{hot}} = \min(|\text{cand}|, \max(3, \lceil 0.05 \cdot |\text{cand}| \rceil))$ files with `hotspot = true`.

### 1.3 Deterministic Hash Function (Zero Non-Determinism)
No pseudo-random generator with mutable state may be used. Every organic variance uses 32-bit FNV-1a mapped to $[0, 1)$:

$$\operatorname{hash}(s) = \frac{h_{|s|} \bmod 2^{32}}{2^{32}}, \quad h_0 = 2166136261, \quad h_{i+1} = \operatorname{imul32}\big(h_i \oplus \operatorname{charCode}(s, i),\, 16777619\big)$$

---

## 2. Technology, Desktop Archetype & Role Classification

### 2.1 Deterministic Precedence Pipeline
For file path `p` with basename `B = baseName(p)` and lowercase extension `E = extOf(B)` (substring after the last `'.'` when index $> 0$, else `''`):
1. **Exact Filename Match (`EXACT_NAMES[B]`):**
   - `Makefile`, `GNUmakefile` $\to$ `Make`; `Justfile` $\to$ `Just`
   - `Dockerfile`, `Containerfile`, `docker-compose.yml`, `docker-compose.yaml` $\to$ `Docker`
   - `CMakeLists.txt` $\to$ `CMake`; `Gemfile` $\to$ `Bundler`; `Rakefile` $\to$ `Ruby`
   - `Procfile`, `.gitignore`, `.gitattributes`, `.editorconfig`, `.flaskenv`, `.env` $\to$ `Config`
   - `LICENSE`, `LICENSE.txt`, `AUTHORS`, `NOTICE` $\to$ `Text`; `LICENSE.md` $\to$ `Markdown`
2. **Framework Convention Match:**
   - If `B == "angular.json"` or `B` matches `/\.(component|module|service|directive|pipe|guard|resolver|interceptor)(\.spec)?\.ts$/i` $\to$ `Angular`.
3. **Extension Lookup (`EXT_MAP[E]`):** Maps extension to canonical technology key in Table 2.2:
   - `py, pyi, pyw` $\to$ `Python`; `js, mjs, cjs` $\to$ `JavaScript`; `ts, mts, cts` $\to$ `TypeScript`; `jsx, tsx` $\to$ `React`
   - `vue` $\to$ `Vue`; `svelte` $\to$ `Svelte`; `astro` $\to$ `Astro`; `html, htm` $\to$ `HTML`; `css` $\to$ `CSS`; `scss, sass` $\to$ `Sass`; `less` $\to$ `Less`
   - `svg` $\to$ `SVG`; `png, jpg, jpeg, gif, webp, ico` $\to$ `Image`
   - `c` $\to$ `C`; `h` $\to$ `C/C++`; `cc, cpp, cxx, hpp, hh, hxx` $\to$ `C++`; `cs` $\to$ `C#`; `rs` $\to$ `Rust`; `go` $\to$ `Go`; `zig` $\to$ `Zig`; `m, mm` $\to$ `Objective-C`; `s, asm` $\to$ `Assembly`; `cu, cuh` $\to$ `CUDA`; `f, f90, f95` $\to$ `Fortran`
   - `java` $\to$ `Java`; `kt, kts` $\to$ `Kotlin`; `swift` $\to$ `Swift`; `scala` $\to$ `Scala`; `groovy` $\to$ `Groovy`; `fs` $\to$ `F#`; `dart` $\to$ `Dart`
   - `rb, rake, gemspec` $\to$ `Ruby`; `php` $\to$ `PHP`; `pl, pm` $\to$ `Perl`; `lua` $\to$ `Lua`; `r` $\to$ `R`; `jl` $\to$ `Julia`; `ex, exs` $\to$ `Elixir`; `erl` $\to$ `Erlang`
   - `sh, bash, zsh, fish` $\to$ `Shell`; `ps1` $\to$ `PowerShell`; `bat, cmd` $\to$ `Batch`
   - `sql` $\to$ `SQL`; `csv, tsv` $\to$ `Data`
   - `json, jsonc, json5` $\to$ `JSON`; `yml, yaml` $\to$ `YAML`; `toml` $\to$ `TOML`; `xml, xsd, xsl, plist` $\to$ `XML`; `ini, cfg, conf, env, properties, editorconfig` $\to$ `Config`; `lock` $\to$ `Lockfile`; `gradle` $\to$ `Gradle`; `cmake` $\to$ `CMake`; `proto` $\to$ `Protobuf`; `graphql, gql` $\to$ `GraphQL`
   - `md, markdown, mdx` $\to$ `Markdown`; `rst` $\to$ `reStructuredText`; `txt` $\to$ `Text`; `adoc, asciidoc` $\to$ `AsciiDoc`; `tex, bib` $\to$ `LaTeX`; `org` $\to$ `Org`.
4. **Dotfile Fallback:** If `B` starts with `'.'` $\to$ `Config`.
5. **Unknown Fallback:** `tech = null`, rendered with `morph = 'lance'` and `habit = 'broad'`.

### 2.2 Canonical Technology & Organ Morphotype Registry

| Technology | Habit | Morphotype | `bg` | `half` / `bg2` | `fg` | Emblem (`text` / `mark`) |
|---|---|---|---|---|---|---|
| `Python` | `broad` | `serpent` | `#3776AB` | `half: #FFD43B` | `#FFFFFF` | S-cleft + dual eyes |
| `JavaScript` | `frond` | `codex` | `#F7DF1E` | — | `#151515` | `text: "JS"` (`corner`) |
| `TypeScript` | `frond` | `codex` | `#3178C6` | — | `#FFFFFF` | `text: "TS"` (`corner`) |
| `React` | `frond` | `codex` | `#20232A` | — | `#61DAFB` | `mark: atom` |
| `Angular` | `frond` | `shield` | `#DD0031` | `half: #C3002F` | `#FFFFFF` | `text: "A"` |
| `Vue` | `frond` | `chevron` | `#41B883` | `bg2: #35495E` | `#FFFFFF` | 3-layer V-chevron |
| `HTML` | `frond` | `shield` | `#E44D26` | `half: #F16529` | `#FFFFFF` | `text: "5"` |
| `CSS` | `frond` | `shield` | `#1572B6` | `half: #33A9DC` | `#FFFFFF` | `text: "3"` |
| `Svelte` / `Astro` / `Sass` | `frond` | `codex` | `#FF3E00` / `#FF5D01` / `#CC6699` | — | `#FFFFFF` | `"Sv"` / `"As"` / `"S"` |
| `Less` | `frond` | `shield` | `#1D365D` | `half: #2B4C7E` | `#FFFFFF` | `text: "L"` |
| `SVG` / `Image` | `frond` / `scale` | `media` | `#0EA5E9` / `#0284C7` | — | `#FFFFFF` | `mark: picture` |
| `C` / `C/C++` / `C++` | `needle` | `hexblade` | `#5C8DBC` / `#5C8DBC` / `#00599C` | — | `#FFFFFF` | `"C"` / `".h"` / `"C++"` |
| `C#` / `GraphQL` | `paired` / `frond` | `hexblade` | `#68217A` / `#E10098` | — | `#FFFFFF` | `"C#"` / `"GQL"` |
| `Objective-C` / `Assembly` / `CUDA` | `needle` | `hexblade` | `#438EFF` / `#6E4C13` / `#76B900` | — | `#FFFFFF` | `"OC"` / `"ASM"` / `"CU"` |
| `Rust` | `needle` | `cogblade` | `#B7410E` | — | `#FFFFFF` | `text: "R"` + cog ring |
| `Go` / `Zig` / `Fortran` | `needle` | `codex` | `#00ADD8` / `#F7A41D` / `#734F96` | — | `#FFF` / `#181818` / `#FFF` | `"Go"` / `"Z"` / `"F90"` |
| `Java` | `paired` | `codex` | `#5382A1` | `bg2: #F8981D` | `#FFFFFF` | `mark: cup` |
| `Kotlin` / `Dart` | `paired` | `codex` | `#7F52FF` / `#0175C2` | `half: #F88909` / `#13B9FD` | `#FFFFFF` | `"Kt"` / `"Dt"` |
| `Swift` | `paired` | `codex` | `#F05138` | — | `#FFFFFF` | `mark: swift` |
| `Scala` / `Groovy` / `F#` | `paired` | `codex` | `#DC322F` / `#4298B8` / `#378BBA` | — | `#FFFFFF` | `"Sc"` / `"Gr"` / `"F#"` |
| `Ruby` / `Bundler` | `broad` / `scale` | `gem` | `#CC342D` | — | `#FFFFFF` | Jewel facets / `"Gem"` |
| `PHP` / `Perl` / `Lua` / `R` / `Elixir` / `Erlang` | `broad` | `codex` | `#777BB4` / `#39457E` / `#000080` / `#276DC3` / `#6E4A7E` / `#A90533` | — | `#FFFFFF` | `"php"` / `"Pl"` / `"Lua"` / `"R"` / `"Ex"` / `"Erl"` |
| `Julia` | `broad` | `codex` | `#9558B2` | — | `#FFFFFF` | `mark: julia` |
| `Shell` / `PowerShell` / `Batch` | `broad` | `console` | `#212730` / `#0F2952` / `#272B33` | `bg2: #374151` / `#1E3A8A` / `#3F4654` | `#57F267` / `#38BDF8` / `#E5E7EB` | `">_"` / `"PS>"` / `"cmd"` |
| `Make` / `Just` | `scale` | `console` | `#283624` / `#262B34` | `bg2: #3D5236` / `#3B4252` | `#A3E635` / `#FBBF24` | `"Mk"` / `"J>"` |
| `SQL` / `Data` | `broad` / `scale` | `datasheet` | `#D97706` / `#217346` | — | `#FFFFFF` | `"SQL"` (`db`) / `"CSV"` (`grid`) |
| `JSON` / `YAML` / `TOML` / `XML` | `scale` | `bract` | `#CA8A04` / `#CB171E` / `#9C4221` / `#0060AC` | — | `#FFFFFF` | `"{ }"` / `"YML"` / `"TML"` / `"</>"` |
| `Docker` / `Config` / `Lockfile` | `scale` | `bract` | `#2496ED` / `#5B6E78` / `#64748B` | — | `#FFFFFF` | `mark: docker` / `gear` / `lock` |
| `Gradle` / `CMake` / `Protobuf` | `scale` | `bract` | `#02303A` / `#DA3434` / `#4A6F8A` | — | `#4ADE80` / `#FFF` / `#FFF` | `"Gr"` / `"CM"` / `"pb"` |
| `Markdown` / `reStructuredText` / `Text` / `AsciiDoc` / `LaTeX` / `Org` | `droop` | `folio` | `#1D63ED` / `#8B5E3C` / `#64748B` / `#4A7C9B` / `#3D6117` / `#5B8C7A` | — | `#FFFFFF` | `"M↓"` / `"RST"` / `"TXT"` / `"AD"` / `"TeX"` / `"ORG"` |

### 2.3 File Structural Role (`roleOf(f)`)
Evaluated in strict order:
1. **`test`:** Any directory segment in `p` (excluding basename) lowercased is in `{"test", "tests", "spec", "specs", "__tests__", "testing"}`, OR `B` matches:
   `/^(test_.*\.py|conftest\.py|.*_test\.(py|go|rb|exs|dart|c|cc|cpp|cxx)|.*_spec\.rb|.*\.(test|spec)\.(js|jsx|mjs|cjs|ts|tsx)|.*(Test|Tests|IT|Spec)\.(java|kt|scala|groovy)|.*Tests?\.(cs|swift)|.*Test\.php|tests?\.rs)$/`
2. **`interface`:** `B` ends with `.d.ts` (case-insensitive), `B == "py.typed"`, or `E` is in `{"h", "hpp", "hh", "hxx", "pyi", "proto", "graphql", "gql", "idl", "thrift", "xsd", "wsdl"}`.
3. **`source`:** All other files.

---

## 3. Macro-Botanical Skeleton & Phyllotaxis Layout Mathematics

```mermaid
flowchart LR
  A["Snapshot JSON"] --> B["Directory Tree + Twig Split (LEAF_CAP=24)"]
  B --> C["Pass-Through Compression + Co-Leader Sector Fan"]
  C --> D["3x Scale Fit + 4x Stagger Foliage Relaxation"]
  D --> E["Pipe-Model Girth (Δ=2) + Tangential Bézier Shaping"]
  E --> F["6-Pass Z-Order Canvas/SVG Compositor"]
```

### 3.1 Phyllotactic Habit Parameters & Aspect Ratios
Each technology belongs to one of six botanical shoot habits:

| Habit | Base Angle $\alpha_0$ | Jitter $\Delta\alpha$ | Petiole Mult $k_p$ | Gap Mult $k_g$ | Opposite Pairs | Branch Fan $k_{\text{fan}}$ | Outward Tilt $\tau$ (rad) |
|---|---|---|---|---|---|---|---|
| `broad` | $38^\circ$ | $18^\circ$ | $1.10$ | $1.05$ | `false` (alternate) | $1.00$ | $0.00$ |
| `needle` | $26^\circ$ | $10^\circ$ | $0.65$ | $0.65$ | `false` (alternate) | $0.82$ | $0.00$ |
| `paired` | $48^\circ$ | $12^\circ$ | $0.90$ | $1.15$ | `true` (decussate) | $1.00$ | $0.00$ |
| `frond` | $62^\circ$ | $10^\circ$ | $0.60$ | $0.60$ | `true` (pinnate) | $1.14$ | $0.10$ |
| `scale` | $25^\circ$ | $8^\circ$ | $0.45$ | $0.50$ | `true` (imbricate) | $0.88$ | $0.00$ |
| `droop` | $96^\circ$ | $14^\circ$ | $1.70$ | $1.05$ | `false` (pendulous) | $1.00$ | $0.24$ |

Canonical organ width-to-length ratios $w_r = W / L$:
- `chevron`: $0.82$, `shield`: $0.78$, `gem`: $0.76$, `cogblade`: $0.74$, `serpent`: $0.72$, `media`: $0.70$, `codex`: $0.68$, `folio`: $0.68$, `bract`: $0.68$, `console`: $0.66$, `datasheet`: $0.66$, `hexblade`: $0.65$, `lance`: $0.48$.

### 3.2 Adaptive Organ Sizing
Let $N_a$ be the total number of `authored` files in `SNAP`. Define adaptive bounds $(L_{\min}, L_{\max}, c_{\text{leaf}})$:
- If $N_a \le 90$: $(L_{\min}, L_{\max}, c_{\text{leaf}}) = (13.5,\, 42.0,\, 1.40)$
- Else if $N_a \le 350$: $(L_{\min}, L_{\max}, c_{\text{leaf}}) = (10.5,\, 37.0,\, 1.18)$
- Else ($N_a > 350$): $(L_{\min}, L_{\max}, c_{\text{leaf}}) = (8.5,\, 32.0,\, 1.00)$

For any file $f$:
$$L_{\text{nom}}(f) = \begin{cases} L_{\min} & \text{if } f.\text{kind} \neq \text{'authored'} \\ \operatorname{clamp}\!\big(c_{\text{leaf}}\sqrt{f.\text{ln}},\, L_{\min},\, L_{\max}\big) & \text{if } f.\text{kind} = \text{'authored'} \end{cases}, \qquad W_{\text{nom}}(f) = w_r(f) \cdot L_{\text{nom}}(f)$$

### 3.3 Twig Grouping (`LEAF_CAP = 24`)
Within any directory node $n$, sort direct files lexicographically by `f.p`. If $|n.f| \le \text{LEAF\_CAP}$, files attach directly along $n$'s limb segment. If $|n.f| > \text{LEAF\_CAP}$, partition $n.f$ by extension `ext`:
- If multiple extensions exist, iterate `ext` in sorted order; if a bucket has $\le \text{LEAF\_CAP}$ files, emit twig `ext:0`; else split evenly into $R = \lceil m / \text{LEAF\_CAP} \rceil$ contiguous runs `ext:0 .. ext:(R-1)`.
- If only one extension exists, split evenly into $R$ runs `ext:0 .. ext:(R-1)`.

### 3.4 Pass-Through Namespace Compression & Balanced Co-Leader Sector Fan
1. **Pass-Through Detection:** A non-root directory node $n$ (`depth > 0`) is a **pass-through conduit** iff it has $\le 2$ visible direct files, $0$ twig groups, and exactly $1$ child directory. Its effective branching depth `effDepth` does **not** increment (`effDepth_child = effDepth_n`), its collapsed label concatenates `label_child = label_n + "/" + child.n`, and its base internode length compresses:
   $$L_{\text{raw}}(n) = \max\!\big(14,\, 30 \cdot 0.82^{\text{effDepth}} \cdot \log_2(n.c + 1)\big)$$
   $$L_{\text{base}}(n) = \begin{cases} \max\!\big(22,\, L_{\text{raw}} \cdot (|\text{vis}(n.f)| > 4 \ ? \ 0.78 : 0.56)\big) & \text{if } \text{depth} = 0 \\ \max\!\big(8,\, 0.28 \cdot L_{\text{raw}}\big) & \text{if } \text{passThrough}(n) \\ L_{\text{raw}} & \text{otherwise} \end{cases}$$
   For a twig group $g$ branching off parent of length $L_{\text{par}}$, $L_{\text{base}}(g) = \max(12,\, 0.56 \cdot L_{\text{par}})$.

2. **Sector Ordering & Angular Allocation:**
   - Sort child items (subdirectories and twigs) descending by authored line mass $s_i$, ties broken by $\operatorname{hash}(\text{key}_i)$.
   - Assign architectural sector weight:
     $$w_i = \sqrt{\max(0.5,\, b_i)} \cdot \left(0.55 + 0.45 \log_2\!\left(2 + \frac{s_i}{80}\right)\right)$$
     where $b_i$ is total file count in item $i$.
   - **Co-Leader Symmetrization:** If $|\text{items}| \ge 2$ and $s_1 \ge 0.45\, s_0$, alternate all items across `right` ($i$ even) and `left` ($i$ odd), ordering `reverse(left) ++ right` so two major pillars fork symmetrically rather than pinning $i=0$ dead-vertical. Otherwise, place $i=0$ as central leader and alternate $i \ge 1$ across `right` ($i$ odd) and `left` ($i$ even): `reverse(left) ++ [item_0] ++ right`.
   - Partition $[-0.5, +0.5]$ proportionally to $w_i / \sum_j w_j$; item $i$'s fraction $\text{fr}_i \in (-0.5, +0.5)$ is the midpoint of its interval. *(In live interactive sessions, cache `fr` per directory until directory lines change by $>10\%$, placing newly created siblings at the outer edge of the sparser side so daily edits never spin existing limbs.)*
   - Total angular spread at `effDepth`:
     $$\text{SP} = k_{\text{fan}}(\text{domHabit}(n)) \cdot \frac{\pi}{180} \cdot \begin{cases} 152^\circ & \text{effDepth} = 0 \\ 96^\circ & \text{effDepth} = 1 \\ 66^\circ & \text{effDepth} \ge 2 \end{cases}$$
   - Child heading angle $a_2$ from parent heading $a_1$ (with upward gravitropism toward $-\pi/2$):
     $$a' = a_1 + \text{fr}_i \cdot \text{SP} + \begin{cases} 0 & \text{if passThrough}(n) \\ \tau \cdot \operatorname{sign}(\text{fr}_i) & \text{otherwise} \end{cases}, \qquad a_2 = \begin{cases} a' & \text{if passThrough}(n) \\ a' + 0.14 \cdot \operatorname{wrap}_{[-\pi,\pi]}\!\left(-\frac{\pi}{2} - a'\right) & \text{otherwise} \end{cases}$$

### 3.5 Shoot Internode Demand, Phyllotactic Placement & Stagger Relaxation
Given world-per-pixel unit $w_u = 1 / s$:
1. **Leaf Axial Footprint:** With $\theta_{\text{jit}}(f) = (\alpha_0 + \operatorname{hash}(f.p)\Delta\alpha)\frac{\pi}{180}$ and petiole world length $p_w = 3.4 \cdot w_u \cdot k_p$:
   $$\operatorname{fp}(f, w_u) = 2\sqrt{\big((0.5\, L_{\text{nom}} w_u + p_w)\cos\theta_{\text{jit}}\big)^2 + \big(0.5\, W_{\text{nom}} w_u \sin\theta_{\text{jit}}\big)^2}$$
2. **Shoot Zone Sizing:** Foliage starts at $u_0 = 0.32$ (`LEAF_ZONE_START`) and caps elongation at $2.15\times$ (`LEAF_ZONE_CAP`). Sum footprints and gaps ($g_w = 3.2 \cdot k_g \cdot w_u$) along even/odd rows ($s_d = i \bmod 2$); for non-paired habits (`pair == false`), offset row $s_d = 1$ by $+0.5(\text{fp}_1 + g_w)$ to form an alternating botanical zigzag. Needed zone length is $\text{need} = \max(\text{row}_0, \text{row}_1)$, giving segment length $L = \operatorname{clamp}(\text{need} / (1 - u_0),\, L_{\text{base}},\, 2.15\, L_{\text{base}}) \cdot f_{\text{stagger}}$.
3. ** Iterative Fit & Stagger Relaxation:**
   - Run 3 initial scale passes starting from $s = 1.5$, updating $s = \min\!\big(2.7,\, \frac{W - 2P_x}{\Delta X},\, \frac{H - P_{\text{top}} - P_{\text{bot}}}{\Delta Y}\big)$ with $P_x = 82$, $P_{\text{top}} = 44$, $P_{\text{bot}} = 88$ (`canonical` mode) or $48$ (`bare` mode).
   - Run up to 4 **stagger passes**: enclose terminal shoot leaves ($u \ge 0.62$) in bounding circles; for any two non-ancestor/descendant shoots whose headings differ by $\le 32^\circ$ and whose circles overlap, adjust the lighter shoot's length multiplier $f_{\text{stagger}} \in [0.72, 1.42]$ along its axis to separate the circles, then recompute $s$. Multiply final $s$ by slack $0.94$.
4. **Shingled Shoots (since 1.0.3):** A shoot's crowding is the length its leaves ask for over the length it may take, read before the stagger cuts it: $c = \dfrac{\text{need} / (1 - u_0)}{2.15\, L_{\text{base}}}$. A shoot of at least $6$ visible leaves with $c > 1.1$ is **shingled**: every leaf keeps its node and its side and lies at one shallow angle, $\theta_{\text{leaf}} = \theta_{\text{shoot}} \pm 24^\circ$, in place of its habit's own. The state is kept between layouts: a shingled shoot stays so while it holds at least $4$ leaves and $c > 0.9$, so a day's work does not flip it; a change of focus starts afresh, as it does for the fan and the scale. The layout never learns of the shingle: the stagger's circles and the fit's box read each shingled leaf where its habit would have put it, so shingling a shoot moves no limb, no scale and no other leaf.

### 3.6 Leonardo Pipe-Model Girth ($\Delta = 2$) & Tangential Quadratic Béziers
1. **Screen Transform & Pipe Girth:** Center horizontally ($o_x = 0.5(W - \Delta X \cdot s) - x_{\min} s$) and anchor above bottom margin ($o_y = H - P_{\text{bot}} - y_{\max} s$). With maximum authored lines $M_{\max} = \max_g g.\text{lb}$ and $W_{\text{trunk}} = 21\text{ px}$:
   $$c_w = \frac{W_{\text{trunk}} - 1.6}{\sqrt{\max(1, M_{\max})}}, \qquad w_{\text{base}}(g) = 1.6 + c_w\sqrt{g.\text{lb}}, \qquad w_{\text{tip}}(g) = 1.6 + c_w\sqrt{g.\text{lt}}$$
   Root trunk basal flare: $w_b = 1.35\, w_{\text{base}}$ on root, else $w_{\text{base}}$. Nodal collar end-width: $w_e = \min\!\big(w_{\text{tip}},\, \max(w_{\text{maxChild}},\, 0.54\, w_{\text{tip}},\, 1.4)\big)$ when children exist, else $w_{\text{tip}}$.
2. **Tangential Bézier Control Point:** Let parent end unit tangent be $\hat{t}_p = (t_{px}, t_{py})$, segment chord $\vec{d} = (x_2 - x_1, y_2 - y_1)$, $L_s = \|\vec{d}\|$, $\text{dot} = (\hat{t}_p \cdot \vec{d}) / L_s$:
   $$C(g) = \begin{cases} \big(x_1 + 0.5\,d_x,\; y_1 + 0.5\,d_y\big) & \text{if root or } |\hat{t}_p \times \vec{d}|/L_s < 10^{-3} \land \text{dot} > 0.999 \\ \big(x_1 + k\, L_s\, t_{px},\; y_1 + k\, L_s\, t_{py}\big) & \text{otherwise, where } k = 0.42 \cdot \max\!\big(0.16,\, 0.5(1 + \max(-0.6, \text{dot}))\big) \end{cases}$$
3. **Re-attaching Leaves & Shoot Tip Trim:** Re-evaluate each leaf's attachment $(a_x, a_y) = B_g(u)$ and tangent angle $\theta_{\text{seg}}(u) = \operatorname{atan2}(B'_y(u), B'_x(u))$ on its curved parent Bézier $B_g$, setting $\theta_{\text{leaf}} = \theta_{\text{seg}}(u) + \delta a$. On childless shoots whose last leaf sits at $u_{\max} \in (0, 0.94)$, trim naked wood at $t_{\text{end}} = \min(1,\, u_{\max} + 0.04)$.

---

## 4. Exact Parametric Geometry of the 12 Organ Morphotypes

### 4.1 Canonical Local Frame & Universal Orientation Invariants
Every organ is drawn in a local frame anchored at its petiole-blade junction $(p_x, p_y)$ at world angle $\theta = \theta_{\text{leaf}}$. Define the **skyward parity**:
$$s_{\text{sky}} = \begin{cases} -1 & \text{if } \cos\theta < -10^{-5} \\ +1 & \text{otherwise} \end{cases}$$
Apply Canvas/SVG transform `translate(px, py) -> rotate(theta) -> scale(1, s_sky)`.
In this **canonical organ frame**:
- $(0, 0)$ is the basal attachment; $(L, 0)$ is the distal botanical apex; $H = W / 2$ is half-width.
- $y < 0$ is **always** the visual skyward ("upper") flank; $y > 0$ is **always** the visual ventral ("lower") flank. Asymmetric desktop features (dog-ear document folds, console titlebars, Python's blue dorsal serpent) therefore **never** render upside down on left-pointing shoots.

> [!CAUTION]
> **Text & Upright Emblem Transform Invariant:** Before drawing any text string or gravity-upright pictorial icon at canonical coordinates $(t_x, t_y)$ inside the `scale(1, s_sky)` frame, you **must** remove mirror reflection:
> - **Axial Text & Checkmarks (`alignAxialText`):** `translate(tx, ty); scale(1, s_sky); if (cos(theta) < -1e-5) rotate(PI);` — guarantees all glyphs read left-to-right within $[-90^\circ, +90^\circ]$.
> - **Gravity-Upright Pictorial Icons (`alignUprightEmblem`):** `translate(tx, ty); scale(1, s_sky); rotate(-theta);` — keeps Java's steaming cup, Docker's containers, padlocks, and framed landscapes upright at $0^\circ$.

### 4.2 Forward-Swept Botanical Serration Operator (`addSerratedFlank`)
Given a quadratic flank from $(x_0, y_0)$ via control $(c_x, c_y)$ to $(x_1, y_1)$ with base Bézier $Q(t) = (1-t)^2 P_0 + 2(1-t)t C + t^2 P_1$:
- If `role != 'test'` or `hull == true`, emit single `quadraticCurveTo(cx, cy, x1, y1)`.
- If `role == 'test'` and `hull == false`, let tooth height $t_h = \max(1.35,\, 0.28\, H_0)$, outward unit normal $\hat{n}$ pointing away from $y = 0$, and forward apex unit vector $\hat{f} = \operatorname{sign}(x_1 - x_0)\frac{P_1 - P_0}{\|P_1 - P_0\|}$. Subdivide $t \in [0, 1]$ into $N = 3$ teeth ($k \in \{0, 1, 2\}$):
  - Sample $M_k = Q\big(\frac{k + 0.36}{3}\big)$, $A_k = Q\big(\frac{k + 0.72}{3}\big)$, $B_k = Q\big(\frac{k + 1}{3}\big)$.
  - Emit `quadraticCurveTo` with control $M_k + 0.25\, t_h \hat{n}$ to tooth tip $A_k + 0.85\, t_h \hat{n} + 0.30\, t_h \hat{f}$, followed by `lineTo` sinus $B_k - 0.20\, t_h \hat{n}$ (or exact endpoint $P_1$ when $k = 2$).

### 4.3 Exact Contour Equations per Morphotype
For padding $(p_x, p_y)$ (`(0,0)` for blade fill, `>0` for outer hulls), set $x_B = -p_x$, $L' = L_0 + p_x$, $\Delta = L' - x_B$, and $H' = H_0 + p_y + (\text{hull} \land \text{test} \ ? \ 0.85\, t_h : 0)$:

1. **`codex`, `serpent`, `console`, `datasheet`, `media` (Rounded Desktop-Tile $\to$ Acuminate Drip-Tip):**
   - Basal corner radius $r_b = 0.40 H'$ (`serpent`) or $0.24 H'$ (all others); shoulder $u_s = x_B + 0.56\Delta$.
   - `moveTo(xB, 0)` $\to$ `lineTo(xB, -H' + rb)` $\to$ `quadraticCurveTo(xB, -H', xB + rb, -H')`.
   - `addSerratedFlank` from $(x_B + r_b, -H')$ via $(x_B + 0.34\Delta, -1.03H')$ to $(u_s, -0.88H')$.
   - Acuminate S-curve apex: `bezierCurveTo(xB + 0.74Δ, -0.72H', xB + 0.87Δ, -0.18H', L', 0)` and symmetric return `bezierCurveTo(xB + 0.87Δ, +0.18H', xB + 0.74Δ, +0.72H', u_s, +0.88H')`.
   - `addSerratedFlank` to $(x_B + r_b, +H')$ $\to$ `quadraticCurveTo(xB, +H', xB, +H' - rb)` $\to$ `closePath()`.
   - **Interior Details:**
     - `codex` / `media`: Top card bevel `fillRect(0, -H, 0.56L, max(0.9, 0.15H))` at $20\%$ white (`12%` dark); midrib parted over $[0.10L, 0.62L]$ around emblem; when $L_{\text{eff}} \ge 20\text{ px}$ (`source`), draw 3 stepped syntax-indentation veinlets at $(0.63L..0.78L, -0.26H)$, $(0.67L..0.84L, -0.12H)$, $(0.64L..0.79L, +0.22H)$.
     - `serpent` (Python): Fill ventral gold `#FFD43B`; clip and fill dorsal blue `#3776AB` above cubic S-cleft from $(0, +0.16H)$ with controls $(0.30L, -0.68H)$ and $(0.60L, +0.68H)$ to $(0.88L, 0)$; stroke S-cleft vein in white; draw eyes of radius $\max(0.85, 0.15H)$ at $(0.25L, -0.34H)$ (`#FFFFFF`) and $(0.54L, +0.34H)$ (`tone(bg, 0.72)`).
     - `console` (Terminal): Fill body `bg`; fill top window bar over $y \in [-H, -0.55H], u \in [0, 0.68L]$ in `bg2` (with 3 window dots `#EF4444`, `#F59E0B`, `#22C55E` at $u = 0.10L, 0.20L, 0.30L$ when $L_{\text{eff}} \ge 18\text{ px}$); draw bold monospace prompt (`>_`, `PS>`, `Mk`) at $(0.34L, +0.20H)$.
     - `datasheet` (SQL / CSV): For `db`, stroke 3 curved drum ribs `(uL, -0.88H) -> quad(u+0.07, 0) -> (uL, +0.88H)` at $u \in \{0.16, 0.36, 0.56\}$; for `grid`, stroke $3\times 3$ orthogonal spreadsheet grid lines over $u \in [0, 0.68L]$; overlay pill-backed `"SQL"` / `"CSV"` label at $(0.34L, 0)$ when $L_{\text{eff}} \ge 13\text{ px}$.

2. **`folio` (45° Dog-Ear Folded Desktop Document Leaf):**
   - Corner radius $r_b = \min(0.22H', 0.11\Delta)$; fold start $u_f = x_B + 0.50\Delta$, fold end $u_e = x_B + 0.70\Delta, y_e = -0.44H'$.
   - `moveTo(xB, 0)` $\to$ rounded corner $(x_B, -H')$ $\to$ `lineTo(uf, -H')` $\to$ diagonal crease `lineTo(ue, ye)` $\to$ `quadraticCurveTo(xB + 0.86Δ, -0.20H', L', 0)`.
   - Ventral flank: `addSerratedFlank` from $(L', 0)$ via $(x_B + 0.68\Delta, +1.04H')$ to $(x_B + 0.32\Delta, +H')$ $\to$ rounded basal corner $(x_B, +H')$ $\to$ `closePath()`.
   - **Interior Details:** Fill sheet in `CC.paper`; fill basal colored spine `u in [0, max(2.2, 0.24L)]` in `bg`; stroke 3 horizontal ruled text-vein lines at $y \in \{-0.38H, 0, +0.38H\}$; draw folded paper triangle `(uf, -H) -> (ue, ye) -> (uf, ye)` in `CC.paperFold` over a $13\%$-alpha drop shadow; render right-side-up filetype badge (`M↓`, `RST`, `TXT`, `TeX`) when $L_{\text{eff}} \ge 16\text{ px}$.

3. **`shield` (Bowed Two-Tone Heraldic Shield Leaf):**
   - `moveTo(xB, -0.94H')` $\to$ `quadraticCurveTo(xB - 0.025Δ, 0, xB, +0.94H')` $\to$ `addSerratedFlank` via $(x_B + 0.38\Delta, +1.04H')$ to $(x_B + 0.68\Delta, +0.82H')$ $\to$ `quadraticCurveTo(xB + 0.86Δ, +0.44H', L', 0)` and symmetric upper return. Split two-tone along $y = 0$ (`bg` for $y < 0$, `half` for $y \ge 0$).

4. **`hexblade` (3-Facet Isometric Hexagonal-Lance Leaf):**
   - Vertices $(x_B, 0) \to (x_B + 0.20\Delta, -0.96H') \to_{\text{serrate}} (x_B + 0.60\Delta, -0.92H') \to_{\text{quad}} (L', 0)$ and symmetric $+y$ return.
   - Shade top-left facet (`y < 0, u < 0.60L` tapering to `0.42L` at `y=0`) with $+18\%$ white highlight and lower-right facet (`y > 0, u > 0.18L`) with $16\%$ black shadow.

5. **`cogblade` (5-Tooth Mechanical Gear-Collar Leaf — Rust):**
   - Hub center $(c_x, 0) = (x_B + 0.32\Delta, 0)$, inner rim $r_{\text{in}} = 0.82H'$, outer tooth rim $r_{\text{out}} = 1.04H'$.
   - Emit 5 trapezoidal gear teeth centered at $\phi \in \{108^\circ, 144^\circ, 180^\circ, 216^\circ, 252^\circ\}$ (base half-angle $11.7^\circ$, tip half-angle $7.2^\circ$), then sweep via `addSerratedFlank` with controls $(x_B + 0.70\Delta, \pm 0.68H')$ to $(L', 0)$. Stroke inner hub ring of radius $0.52H'$ at $(0.32L, 0)$.

6. **`chevron` (Vue) & `gem` (Ruby):**
   - `chevron`: Basal V-notch from $(x_B, -0.96H') \to (x_B, -0.46H') \to (x_B + 0.44\Delta, 0) \to (x_B, +0.46H') \to (x_B, +0.96H')$ with outer flanks converging to $(L', 0)$; fill outer `#41B883`, inner `#35495E` to $0.64L$, core `#FFFFFF` to $0.34L$.
   - `gem`: Pentagonal crown $(x_B, -0.52H') \to (x_B + 0.28\Delta, -0.98H') \to (L', 0) \to (x_B + 0.28\Delta, +0.98H') \to (x_B, +0.52H')$; stroke internal crown/pavilion facet lines $(0.28L, -0.96H)\text{–}(0.28L, +0.96H)$ and $(0, \pm 0.50H)\text{–}(0.92L, 0)$.

7. **`bract` (Tabbed Config / Manifest Card-Scale):**
   - Upper edge carries a stepped folder/config tab: $(x_B, -H') \to (x_B + 0.34\Delta, -H') \to (x_B + 0.41\Delta, -0.80H') \to (x_B + 0.58\Delta, -0.80H') \to_{\text{quad}} (L', 0)$, with rounded ventral return at $+0.92H'$.

8. **`lance` (Unknown-Extension Botanical Fallback):**
   - Symmetric biconvex quadratic curves from $(x_B, 0)$ via $(x_B + 0.38\Delta, \pm 1.12H')$ to $(L', 0)$.

### 4.4 Structural Role Morphisms (Applied Uniformly Across Morphotypes)
- **`interface` (Blueprint Lower-Half Chamber):** Clip to organ contour; fill ventral half $y \in [0, +H]$ with blueprint chamber `#EBF5FF` (`#172130` dark), stroke vertical/horizontal blueprint grid lines ($u \in \{0.22L, 0.44L, 0.66L\}$ and $y = 0.50H$) in $32\%$ `CC.blueprint`, stroke dividing spine $(0,0)\text{–}(0.96L,0)$ in solid `CC.blueprint`, and shift emblem to $(t_{cx}, -0.46H)$ at $0.82 H$ scale.
- **`test` (Serrated Margin + Verification Checkmark):** Lateral flanks serrate via §4.2, and when $L_{\text{eff}} \ge 16\text{ px}$, call `alignAxialText(ctx, 0.77L, 0, ang, skyFlip)` and stroke a crisp verification `✓` of radius $c_s = \max(2.2, 0.085L)$ through $(-0.75c_s, 0) \to (-0.15c_s, +0.65c_s) \to (+0.85c_s, -0.60c_s)$.
- **`deleted` (`s == 'D'` — Skeletal Abscission Leaf):** Stroke dashed petiole `[2, 2]` in `CC.D`; fill silhouette in $10\%$ `CC.D` (`15%` dark), stroke perimeter in `CC.D`, and stroke naked internal midrib + 3 pairs of lateral ribs at $u \in \{0.28, 0.52, 0.74\}$.

---

## 5. Chromatic System, Vascular Sap, Calyxes & Canonical Compositing

### 5.1 Theme Token Specification

| Token | Light Theme | Dark Theme | Semantic Role |
|---|---|---|---|
| `bg` / `rim` | `#FAF9F5` | `#0E1116` | Canvas ground & crisp separation halo |
| `ink` / `muted` | `#1C2026` / `#5C6570` | `#ECF2F8` / `#8B949E` | Typography & secondary stats |
| `wood` / `dormant` | `#856547` / `#D8DEE6` | `#9C7A58` / `#29303B` | Neutral heartwood & matte dormancy target |
| `paper` / `paperFold` | `#FBF9F3` / `#FFFFFF` | `#2D3544` / `#4E5B73` | `folio` document sheet & folded corner flap |
| `consoleBg` / `consoleRim` | `#1F2630` / `#11161D` | `#273140` / `#687B96` | `console` terminal body & lifted dark bezel |
| `A` / `M` / `R` / `D` | `#1A9A50` / `#D97706` / `#2563EB` / `#DC2626` | `#3FB950` / `#E3B341` / `#58A6FF` / `#F85149` | Git Added / Modified / Moved / Deleted |
| `warn` / `hot` / `blueprint` | `#DC2626` / `#EA580C` / `#0284C7` | `#F85149` / `#FF944D` / `#38BDF8` | `>warn_lines` rim / hotspot dash / interface |

**Matte Dormancy Interpolation:** Untouched (`!active && s != 'D'`) authored organs stay **100% opaque** ($\alpha = 1.0$) and blend RGB channels toward `CC.dormant` by $t_{\text{pull}}$ in both themes (`0.34 * t_pull` on `fg` glyphs; $0.44$ and $0.48$ before 1.0.2, when the untouched canopy out-shouted the changes). $t_{\text{pull}}$ follows the organ's rank, read from the file's name alone (`rankOf`): $0.55$ for source and interface files, $0.74$ for tests, and $0.85$ for prose, config and data (the `droop` and `scale` habits) and for an unknown technology, so that at rest the code stands in front of what surrounds it. An active organ keeps its full pigment whatever its rank.

### 5.2 Cylindrical Living Bark & Vascular Sap Conduits
1. **Technology-Tinted Heartwood (`woodBark`):** Convert dominant technology `bg` to HSL $(h, s, l)$. Clamp saturation $s' = 0$ if $s < 0.08$ else $\min(s, \text{active} \ ? \ 0.68 : 0.42)$, and lightness $l' \in [0.34, 0.48]$ (light) or $[0.38, 0.56]$ (dark). Blend `hslHex(h, s', l')` toward `CC.wood` by $0.5$ (active) or $0.8$ (dormant, plus $0.25$ toward `CC.dormant`). Blend child wood $25\%$ toward parent wood (`blend(ownWood, par.wood, 0.25)`).
2. **Cross-Sectional Cylindrical Shading:** For limbs with $w \ge 3.0\text{ px}$, apply a linear gradient across the limb cross-section normal aligned with light vector $\vec{L} = (-0.6, -0.8)$: stop `0.0` = `tone(wood, 1.16)` (`1.24` dark), stop `0.48` = `wood`, stop `1.0` = `tone(wood, 0.78)` (`0.74` dark), flanked by $0.65\text{ px}$ side contours.
3. **Vascular Phloem Sap Conduits:** On every branch segment with `hot > 0`, collect active state counts $c_k > 0$ for $k \in [\text{'A'}, \text{'M'}, \text{'R'}]$. Stroke smooth Bézier polylines offset across $[-0.23 r, +0.23 r]$ of the limb cross-section with width $s_w = \min(0.34 w,\, \max(1.05,\, 0.78\sqrt{c_k}))$ at $\alpha = 0.90$.

### 5.3 Botanical Calyx Cup & Unified Bi-Color Hazard Hull
- **Separated Active State Channel:** Every organ's immediate `0px` perimeter is stroked in its **own** darkened/lightened brand bezel (`tone(bg, 0.70)` light / `1.28` dark) so red or yellow icons never suffer hue clash. Active organs add:
  1. Soft outer aura fill at `(padX=1.8, padY=1.4)` in `22%` (`28%` dark) `stateCol`.
  2. Crisp separated semantic outline at `(1.35, 0.95)` in `stateCol` (`width = max(1.15, 0.045L)`).
  3. **3-Pointed Botanical Calyx Cup** cradling $(0,0)$ with width $c_w = \max(2.6, 0.16L)$ and height $c_h = \max(2.6, 0.56H)$ filled in `stateCol` and rimmed in `0.7px CC.rim`.
- **Single-Ring Diagnostic Hull** at `pad = active ? 3.3 : 2.2` (`hull = true`):
  - `ln > warn_lines` only: solid `1.05px` stroke in the organ's own tone, `tone(bg, 0.58)` (`1.45` dark). Red is kept for the deleted state (since 1.0.2; a red ring on every large file was the loudest thing in the drawing).
  - `hotspot` only: dashed `[2.6, 2.4]` `1.35px CC.hot` stroke.
  - **Both Monolith & Hotspot:** single **Bi-Color Hazard Hull** — the same `1.05px` own-tone base stroke overlaid along the exact same path by `[3.6, 3.6]` `1.55px CC.hot` dashes.

### 5.4Exact 6-Pass Z-Order Compositing Pipeline
To render at CSS viewport $(W, H)$ and pixel ratio $\text{DPR}$ (`canvas.width = W * DPR`, `ctx.setTransform(DPR, 0, 0, DPR, 0, 0)`):

1. **Pass 1 — Ground Horizon & Root Collar:** Fill background `CC.bg` (unless `transparent`). At trunk foot $(r_x, r_y)$, render a $0.14$-aspect radial ground shadow of radius $5.2\, w_b$, then render one pair of short quadratic root collars, left and right, each reaching $0.78\, w_b$ from the axis and rising $0.75\, w_b$ up the trunk (since 1.0.2; the wide buttress flares, up to $2.3\, w_b$ a side, read as a skirt and drew the eye), carrying sap traces when root manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `Dockerfile`, etc.) are active.
2. **Pass 2 — Opaque Cylindrical Living Bark:** Sort branch/twig segments ascending by `depth`, then descending by `w`. Render closed capsule-Bézier hulls (`N=20` samples on trunk, `N=12` on branches) + transverse bark-scar rings at compressed `passThrough` nodes.
3. **Pass 3 — Vascular Phloem Sap Conduits:** Stroke continuous `A / M / R` sap strands over active segments in the same parent-to-child order.
4. **Pass 4 — Dormant Foliar Organs (Background Canopy):** Filter leaves where `!active(g)`, sort descending by `g.len` (largest behind smallest), and invoke `renderOrgan` with `0.65px CC.rim` separation halo.
5. **Pass 5 — Active & Deleted Foliar Organs (Foreground Canopy):** Filter leaves where `active(g) || s == 'D'`, sort descending by `g.len`, and invoke `renderOrgan` so active changes are **never** occluded by dormant foliage.
   - In passes 4 and 5 the leaves of a shingled shoot (3.5) trade the size order among themselves for the order along the shoot, base first, so each leaf shows a strip past the one painted after it.
6. **Pass 6 — Exterior-Sector Folder Callouts & Canonical Specimen Bar (`canonical` mode):**
   - Select up to $6$ primary landmark limbs (`effDepth == 1`, `!passThrough`, $g.\text{ln} \ge \max(60,\, 0.038 \cdot \text{totalLines})$). Compute each subtree's leaf-weighted centroid $(\bar{x}_S, \bar{y}_S)$ and bounding envelope $[x_{\min,S}, x_{\max,S}]$, anchor on the subtree's main limb $65\%$ toward $(\bar{x}_S, \bar{y}_S)$, and place a `[📁 label · lines]` capsule strictly on the subtree's outward side ($\operatorname{sign}(\bar{x}_S - x_{\text{fork}})$) minimizing overlap cost against leaves and branches.
   - Render the $38\text{ px}$ bottom **Canonical Herbarium Specimen Bar**: repository folder icon + name + file/line/active summary (left), top $5$ technologies with miniature `14.5px` technobotanical organs and line shares (center), and semantic key (right).
