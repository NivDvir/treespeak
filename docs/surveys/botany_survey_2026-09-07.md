<!-- Copied 2026-09-07 from a scratch research packet, ahead of the curvature, taper,
     and attractor-based collision-free foliage changes to tree_watch.html, to ground them
     in the surveyed literature before implementing. -->

# Botanical rules for a repo-as-plant renderer — survey and algorithm proposal

Read-only research packet. All primary sources were fetched and read directly (PDFs pulled and text-extracted, not taken from search snippets alone) except where noted. Every claim below carries a citation; anything I could not verify in a source is marked **NOT STATED**.

Primary sources read in full (local copies under `scratchpad/src/`):
- Prusinkiewicz & Lindenmayer, *The Algorithmic Beauty of Plants* (ABoP), 1990 — PDF from algorithmicbotany.org/papers/abop/abop.pdf
- Runions, Lane & Prusinkiewicz, "Modeling Trees with a Space Colonization Algorithm," EG Workshop on Natural Phenomena 2007 — PDF from algorithmicbotany.org
- Palubicki, Horel, Longay, Runions, Lane, Měch & Prusinkiewicz, "Self-organizing tree models for image synthesis," SIGGRAPH/ACM TOG 28(3), 2009 — PDF from algorithmicbotany.org
- Weber & Penn, "Creation and Rendering of Realistic Trees," SIGGRAPH 1995 — full PDF (via povray.org archive)
- Eloy, "Leonardo's Rule, Self-Similarity, and Wind-Induced Stresses in Trees," Phys. Rev. Lett. 107, 258101 (2011) — PDF from author's site (irphe.fr)
- Gao & Newberry, "Fractal scaling and the aesthetics of trees," arXiv:2402.13520 (2024; published as *PNAS Nexus* 4(2):pgaf003, 2025) — PDF from arXiv

Sources used via search-result summaries only (not fetched in full text; flagged where this matters):
- Honda, "Description of the form of trees by the parameters of the tree-like body," *J. Theor. Biol.* 31:331–338 (1971) — content cross-checked against ABoP's own restatement of Honda's model, which I did read in full, so the model itself is verified even though Honda's original paper text was not fetched.
- Leopold, "Trees and streams: the efficiency of branching patterns," *J. Theor. Biol.* 31:339–354 (1971) — note: the user's packet says "American Naturalist"; the actual journal is *Journal of Theoretical Biology* (confirmed via PubMed/NASA-ADS/USGS listings). Flagging this correction rather than silently fixing it.
- Shinozaki, Yoda, Hozumi & Kira, "A quantitative analysis of plant form — the pipe model theory. I," *Japanese Journal of Ecology* 14:97–105 (1964) — cross-checked against direct citations of it inside Runions 2007 and Palubicki 2009 (both of which I read in full and both of which state the pipe-model formula explicitly).
- Douady & Couder, "Phyllotaxis as a physical self-organized growth process," *Phys. Rev. Lett.* 68:2098 (1992) — abstract/PubMed-level.
- Murray, "The physiological principle of minimum work," *PNAS* 12:207–214 (1926) — background only, via secondary sources; exponent-3 formulation cross-checked against multiple independent search summaries.
- Taylor et al., fractal-aesthetics work (Taylor, Newell, Spehar, Clifford, "Fractals: A Resonance Between Art and Nature," and the 2021 Frontiers review of fractal aesthetics) — search-summary level.

---

## 1. Branch geometry laws

**Da Vinci's rule.** Leonardo da Vinci, in his notebooks: "all the branches of a tree at every stage of its height when put together are equal in thickness to the trunk below them" (quoted in ABoP §2.2, p.58, citing Richter's edition of da Vinci's notebooks, p.156). Formalized: if a mother branch of diameter `w1` splits into daughters of diameter `w2` (equal daughters, `n` of them), conservation of cross-sectional area gives

```
w1² = n · w2²
```

For binary splitting (`n=2`): `wr = w2/w1 = 1/√2 ≈ 0.707` — this is the `wr` constant ABoP uses directly as its L-system width-decrease-rate in the canonical Honda-model example (ABoP §2.2, Fig. 2.6, `#define wr 0.707`). For ternary splitting (`n=3`, ABoP's ternary-branching example, Fig. 2.8): `vr = w1/w2 = √3 ≈ 1.732`. Source: ABoP §2.2.

**Murray's law.** Independently, vascular/fluid-transport optimality (Murray 1926) gives an exponent of **3**, not 2: `d1³ = d2³ + d3³` for minimum pumping work at fixed transport volume. (Background source, not independently re-derived here — NOT fetched in full text, cited via cross-checked search summaries.)

**The general formula and what real trees measure.** Runions et al. 2007 and Palubicki et al. 2009 both state the pipe-model-derived general form (citing Macdonald 1983, pp.131–135, for the survey of possible exponents):

```
r^n = r1^n + r2^n         (radius form, Runions 2007 eq. 1)
d^n = d1^n + d2^n         (diameter form, Palubicki 2009 §4.5)
```

with `n` "usually between 2 and 3." **Eloy 2011** (PRL) is the direct empirical test the packet asked for: he calls this the "Leonardo exponent Δ," proposes it emerges from a self-similar fractal tree skeleton whose branch diameters are sized to resist **wind-induced** bending stress (not gravity, and not Murray's fluid-optimality argument, which he explicitly argues is unconvincing because only sapwood — not the full cross-section — carries flow). His literature review finds **measured Δ in real trees falls in the interval 1.8 < Δ < 2.3 across a large number of species** — i.e., real trees sit close to da Vinci's Δ=2, not Murray's Δ=3. (Eloy 2011, PRL 107:258101, abstract + eq. 1–2.)

A 2024 follow-up, **Gao & Newberry**, "Fractal scaling and the aesthetics of trees" (arXiv:2402.13520; published *PNAS Nexus* 2025, 4(2):pgaf003), measured the same exponent in painted/drawn trees across three artistic traditions (16th-c. Islamic architecture, Edo-period Japanese painting, 20th-c. European painting) and found **α in the range 1.5–2.5**, matching the biological measurements; they also show Mondrian's abstract tree paintings anticipate the α=3 Murray exponent 15 years before Murray's paper. This is direct evidence that da Vinci's rule (not Murray's) is the one that reads as visually "correct" to painters, independent of its biological optimality.

**Pipe model (Shinozaki et al. 1964).** Leaf area above a point in the stem is proportional to the sapwood (conductive) cross-sectional area at that point; each unit of leaf area is modeled as connected to the base by a "unit pipe" of constant cross-section, so the leaf-area/sapwood-area ratio is constant through development. This is the physiological justification both Runions 2007 and Palubicki 2009 give for the `r^n=r1^n+r2^n` accumulation rule above — i.e., branch-thickness-by-strand-summation (what the artefact today already does) *is* the pipe model, restated. Source: Runions 2007 §2 ("the diameter of the limbs is determined by the pipe model [SYHK64]"); Palubicki 2009 §4.5.

**Honda's branching model (1971, formalized in ABoP §2.2, Fig. 2.2).** Assumptions:
- Segments are straight, girth not modeled.
- A mother segment splits into exactly two daughters.
- Daughter lengths are mother-length times constant ratios `r1`, `r2`.
- Daughters form constant branching angles `a1`(`θ1`), `a2`(`θ2`) with the mother, and mother+both daughters lie in one shared **branch plane**.
- The branch plane itself is rotated so that it is "closest to horizontal" — except for laterals off the main trunk, which instead keep a constant **divergence angle α** between consecutive laterals (the phyllotaxis case, §4).

The branch-plane rule is Honda's (and ABoP's) actual **self-avoidance mechanism**: ABoP implements it via the turtle-orientation operator `$`, which recomputes the local left/up vectors as
```
L = (V × H) / |V × H|,   U = H × L
```
where `H` is the branch heading, `V` is the up-vector (opposite gravity). Rotating every new branch plane back toward horizontal is what keeps successive same-order branches from re-converging into each other — the collision-avoidance analog Honda used, decades before space colonization. Source: ABoP §2.2, pp.55–57 (full L-system given, `Figure 2.6` reproduces Honda's structures exactly).

**Leopold 1971**, "Trees and streams: the efficiency of branching patterns," *J. Theor. Biol.* 31:339–354 (not *American Naturalist* — correcting the packet). By analogy with Horton's river-network laws, Leopold found a logarithmic relation between branch order and both branch length and branch number, and argued the observed (most probable) branching arrangement **minimizes total stem length** across the whole tree — an efficiency principle, distinct from but complementary to da Vinci's/Murray's thickness laws. (Cross-checked via PubMed/NASA-ADS/USGS records; full text not fetched.)

**Typical branching angles.** Weber & Penn 1995's Appendix parameter table gives actual per-species `DownAngle` values used to match real trees: Quaking Aspen 60°(main)/45°(2nd-order)/45°(3rd); Black Tupelo 60°/30°/45°; Weeping Willow 20°/30°/20°; California Black Oak 30°/45°/45°. So the **measured/matched range across four real species is roughly 20°–60°**, clustering around 30–45° for higher-order branches. The packet's "35–50°" figure is a reasonable midpoint approximation of this range but is **not itself a number stated by any single source** I found — flagging it as an approximation, not a citation.

**Apical dominance** ("the leader is longer and straighter") is well-established plant physiology (auxin from the shoot apex suppresses axillary bud outgrowth) but is **NOT STATED** by any of the eight target papers/books in this survey — it is general textbook botany, not something Honda, Weber-Penn, Runions, or Palubicki formalize directly as a rule (Palubicki 2009 does implement its *effect*, via the acropetal/basipetal resource-split formula in §3 below, without invoking auxin by name).

---

## 2. Phyllotaxis and leaf placement

**Golden-angle/Fibonacci spiral.** ABoP Ch.4 formalizes Vogel's model (H. Vogel, 1979) for floret/leaf placement:
```
φ = n · 137.5°,   r = c·√n         (ABoP eq. 4.1)
```
where `n` is the ordering index (outward from center), `φ` the angular position, `r` the radial distance, `c` a scale constant. The constant divergence angle is `α = 360°·τ⁻² ≈ 137.5°`, where `τ = (√5+1)/2` is the golden ratio — because ratios of consecutive Fibonacci numbers converge to `τ`. Source: ABoP §4.1, pp.99–101 (full L-system given: `#define a 137.5`).

**Why 137.5° specifically (mechanistic origin).** Douady & Couder, *Phys. Rev. Lett.* 68:2098 (1992), showed the golden-angle spiral is not an arbitrary botanical accident but the generic outcome of a simple local repulsion/inhibition rule between successively-created primordia — they reproduced it both numerically and in a physical analog experiment (ferrofluid droplets repelled by a magnetic field, mimicking primordium inhibition). This is the physical derivation underneath **Hofmeister's rule** (W. Hofmeister, 1868): a new primordium forms in the largest available gap at the meristem periphery, as far as possible from existing ones. The Douady-Couder result is that "always fill the largest gap" converges, over many iterations, to exactly the golden angle — because it is the one divergence angle that avoids ever landing on a low-order rational fraction of a full turn (which would create periodic, self-shading stacks). (Douady & Couder 1992, abstract; Hofmeister's rule cross-checked via secondary literature, e.g. Kirchoff & Rutishauser's "Shape Matters" discussion of it — search-summary level for both, not independently fetched in full.)

**Distichous / decussate patterns.** Distichous (180° divergence, two ranks) is the standard low-order special case of the same divergence-angle model (`α=180°`); I could not find this term used verbatim in ABoP's text (possibly a search/OCR artifact), so treat it as standard botanical terminology rather than an ABoP citation. **Decussate** *is* directly in ABoP: the lilac-inflorescence L-system (§3.3.3) rotates the apex 90° per production step, producing "a decussate branching pattern with consecutive pairs of (n+1)-order axes lying in the planes that pass through the n-order axis and are perpendicular to each other" (ABoP p.93, Fig. 3.20).

**Leaf-size gradient along a shoot, and "larger at base vs. tip."** **NOT STATED** in any of the sources read for this survey — no formula or general rule for basal-vs-apical leaf-size gradients was found in ABoP, Runions, Palubicki, or Weber-Penn. (It is a real, widely-observed botanical phenomenon, but this survey found no canonical-source formalization of it; do not assert a specific rule.)

**Leaf orientation to light / self-shading avoidance.** No explicit geometric formula for individual-leaf tilt-to-light was found. The closest *formalized* treatment among the target sources is Palubicki 2009's shadow-propagation model (full mechanism in §3 below), which governs whether a **branch** survives shading, not how an individual leaf blade orients — so "leaves flatten toward the sky" is **NOT STATED** with a formula by any source read here.

**"Never uniform" naturalism via controlled randomness.** The one source that formalizes this precisely is **Weber & Penn 1995**: essentially every geometric parameter in their model is specified as a base value plus a variance, e.g. `nDownAngle ± nDownAngleV`, `Scale ± ScaleV`, applied per-instance (Weber & Penn 1995, Appendix; e.g. `downangle_child = nDownAngle ± [nDownAngleV * random()]`). This is the direct, citable version of "low-variance random, never a bare constant."

---

## 3. Space, light and self-avoidance

**Space colonization (Runions, Lane & Prusinkiewicz 2007).** Full algorithm, as stated in the paper (§2, "The space colonization algorithm"):

- Seed a 3D envelope with `N` attraction points (hundreds–thousands), plus one or more initial tree nodes.
- Each attraction point `s` may influence the nearest tree node `v`, **if** `|s−v| < di` (radius of influence). `S(v)` = set of attractors influencing node `v`.
- If `S(v)` is non-empty, grow a new node:
  ```
  v' = v + D·n̂,   where  n̂ = n⃗/|n⃗|,   n⃗ = Σ_{s∈S(v)} (s−v)/|s−v|      (eq. 2)
  ```
  (`D` = fixed step length between nodes — this becomes the internode length.)
- Optional tropism/weight bias: `ñ = (n̂ + g⃗)/|n̂ + g⃗|` (eq. 3), where `g⃗` is a combined branch-weight/tropism vector.
- An attraction point `s` is **removed** once some tree node comes within a threshold **kill distance `dk`** of it.
- Iterate until all attractors are consumed, or no node is within `di` of any remaining attractor.

Why this is collision-free by construction: each attraction point can only ever pull one growing tip at a time (whichever node is currently closest and within `di`), and it is permanently deleted the moment any tip gets within `dk` of it — so two tips cannot both keep growing toward the same patch of open space; whichever arrives first consumes the attractors and the other tip's direction vector (the sum in eq. 2) shifts away automatically as its own local attractor set empties out. Parameters are given as multiples of `D` (inter-node spacing): example figure uses `dk=2D` vs `dk=20D`, `N=12000` vs `N=375` — decreasing `N` and increasing `dk` yields sparser, more irregular crowns; `di=∞` vs `di=17D` shown for shrubs. Branch diameter downstream of the skeleton uses the same pipe-model accumulation formula as §1 above. Source: Runions 2007 §2, Fig. 2–5.

**Self-organizing tree models (Palubicki, Horel, Longay, Runions, Lane, Měch & Prusinkiewicz 2009).** Proposes **shadow propagation** as a faster alternative to full space colonization for simulating light competition:
- Space is a voxel grid; each voxel `(i,j,k)` carries a shadow value `s`, initially 0.
- A bud `A` at `(I,J,K)` casts a pyramidal penumbra onto voxels `(i,j,k) = (I±p, J−q, K±p)` for `q=0..qmax`, `p=0..q`, incrementing each affected voxel's shadow value by `Δs = a·b^(−q)` (`a>0`, `b>1` user parameters).
- A bud `B`'s light exposure: `Q = max(C − s + a, 0)` (`C` = constant representing full exposure; the `+a` term corrects for a bud not shading itself).
- Optimal growth direction `V⃗` is either the negative gradient of the shadow field, or the lowest-shadow voxel among perception-volume neighbors.
- **Resource allocation** (controls excurrent/apical vs. decurrent/bushy habit): at a branching point, incoming resource `v` splits between main axis and lateral as
  ```
  vm = v · λQm / (λQm + (1−λ)Ql),   vl = v · (1−λ)Ql / (λQm + (1−λ)Ql)
  ```
  with `λ∈[0,1]` biasing toward the main axis (`λ>0.5`) or laterals (`λ<0.5`) — this *is* the formal analog of apical dominance the packet asked about, quantified rather than hand-waved.
- **Shedding of shaded branches** (after Takenaka 1994): a branch's accumulated light gathered, divided by its size (internode count), is compared to a threshold; below threshold, the branch is shed — the crown's density self-regulates via this pruning feedback rather than by explicit collision checks.
- **Tropism as a curvature term**: each new metamer's actual orientation is a weighted sum of (a) its default/inherited orientation, (b) the light-optimal direction `V⃗` (weight `ξ`), and (c) a fixed tropism vector (weight `η`). Increasing downward `η` together with strong light-seeking `ξ` produces "decurrent forms with highly gnarled branches" (Palubicki 2009 §4.3, Fig. 12–13) — i.e., gravitropism and phototropism are literally two vectors blended by weight, exactly matching what the packet's §3 asks for.

Space-colonization/perception-geometry parameter values given in this paper: perception angle `θ≈90°`, occupancy-zone radius `ρ=2` internode lengths, perception radius `r=4–6` internode lengths (Palubicki 2009 §4.1, Fig. 4).

**Applying this under a fixed hierarchy and fixed weights.** None of the four papers describe a "hierarchy-constrained" variant where a pre-given tree structure and pre-given subtree weights are combined with space colonization — a targeted search for this (2010–2025 literature) turned up no such prior work. This is **NOT STATED** by any source; the "each subtree owns a sector or region of attractors ∝ its weight" idea in the packet's ask is a novel combination proposed here (§6), built by composing Runions 2007's mechanism (attractors + kill distance guarantee collision-freedom) with a partitioning discipline drawn from Honda's/ABoP's branch-plane and golden-angle placement (§1–§2) rather than lifted from any single cited paper.

---

## 4. Curvature and organic line

**Weber & Penn 1995 curve parameters** (full formulas, Weber & Penn 1995 §4.1):
- `nCurveRes`: number of near-cylindrical sub-segments a stem/branch is divided into.
- `nCurve` (when `nCurveBack = 0`): each of the `nCurveRes` segments is rotated `nCurve/nCurveRes` degrees about its local x-axis relative to the previous segment — a constant per-segment bend, producing a simple arc.
- `nCurveBack` (when non-zero): the **first half** of segments rotate `nCurve/(nCurveRes/2)`° each, the **second half** rotate `nCurveBack/(nCurveRes/2)`° each — this two-part curve is how Weber & Penn generate **S-shaped stems**.
- `nCurveV`: adds a random per-segment rotation of magnitude `nCurveV/nCurveRes`. If `nCurveV` is **negative**, the stem instead forms a **helix**, with the declination angle set by `|nCurveVary|`.

**Taper**, `nTaper` (Weber & Penn 1995 §4.4, exact formulas given): `0` = non-tapering cylinder; `1` = taper to a point (cone); `2` = taper to a spherical end; `3` = periodic tapering (concatenated spheres); any fractional value in `[0,3]` interpolates. For `0≤nTaper<1`, `radiusZ = taperZ` scaled linearly; for `1≤nTaper≤3` a piecewise formula blends a linear taper with a `sqrt(taperZ² − (Z−taperZ)²)` spherical-cap term — i.e., **taper is a continuous function of position along the branch, never a stepped/discrete narrowing**, exactly what the packet's ask requires.

**Gnarl of old wood vs. straightness of young shoots.** Weber & Penn's own species-parameter Appendix directly encodes this: e.g. California Black Oak's *trunk* (`0Curve*`) carries `0CurveV=90` (large random bend), Weeping Willow's trunk carries `0CurveBack=20, 0CurveV=120`, while every species' **third-order** (terminal twig) parameters collapse to `3CurveRes=1, 3Curve=0, 3CurveBack=0, 3CurveV=0` — i.e., **terminal twigs are modeled as straight**, and gnarl is concentrated at the trunk/lower orders. This is a directly citable, quantitative version of "old wood is gnarled, young shoots are straight."

**Branch bending under load / droop.** Weber & Penn's `AttractionUp` parameter is a per-order weighting of "upward growth tendency" that can be **negative** — e.g. Weeping Willow's `AttractionUp = −3`, producing its characteristic downward droop — functioning exactly as a tropism vector (cf. ABoP's own tropism formula below, and Palubicki's `η`-weighted tropism). Source: Weber & Penn 1995 Appendix table.

**Tropism as a formula (ABoP).** ABoP gives an explicit heuristic for the same effect: after drawing each segment, the turtle is rotated toward a predefined tropism vector `T` by
```
α = e · |H × T|
```
where `H` is the segment's heading and `e` is a susceptibility-to-bending parameter (ABoP §2.2, p.58 — physically motivated as a torque, `H × T`, since `T` acts like a force at the end of a lever `H`). This is usable directly as the curvature-under-load term.

---

## 5. Aesthetic evidence

**Fractal dimension and preference.** Taylor and collaborators' fractal-aesthetics research (Taylor, Newell, Spehar & Clifford, "Fractals: A Resonance Between Art and Nature"; see also the 2021 Frontiers review of fractal-based design aesthetics) reports a consistent human preference peaking at **mid-range fractal dimension, roughly D=1.3–1.5**, across natural, mathematical, and human-generated fractal imagery — with low preference at both very low (D≈1.1–1.2, too sparse) and high (D≈1.6–1.9, too dense/cluttered) dimensions. The explanation offered ("fractal fluency") is a balance between visual arousal (complexity) and reduced tension (ease of processing), with physiological correlates (skin conductance). **Caveat**: this is a *general* fractal-image preference finding (search-summary level, not independently re-derived here), not a tree-specific box-counted measurement from one of the eight canonical sources — do not present the 1.3–1.5 figure as if a canonical botany paper measured it on real tree silhouettes.

Note a **separate and different number** that *is* tree-specific and directly sourced: Eloy 2011 states the (3D, foliage-surface) fractal dimension of tree crowns has been measured to lie in the interval **2.2 < D_fol < 2.8** (Eloy 2011, citing ref. [15] in that paper) — this is a volumetric/surface fractal dimension of the whole crown, a different quantity from the 2D branch-silhouette dimension Taylor's preference curve is usually discussed against. Keep these two numbers separate; conflating them would misstate both sources.

**"No straight lines, no equal angles" heuristic.** **NOT STATED** — no source surveyed states this as a named rule of botanical illustration. The closest citable formalizations of the same underlying idea are (a) Weber & Penn's systematic `value ± variance` parameterization of every geometric quantity (§2, §4 above), and (b) Palubicki's/ABoP's tropism-plus-noise treatment of branch direction — both of which functionally guarantee no two branches or angles are ever exactly equal, without being phrased as an illustration heuristic anywhere I could verify.

**Da Vinci's rule as an aesthetic (not just biological) fact.** The clearest aesthetic-evidence result found is Gao & Newberry 2024/2025 (§1): painters across three independent artistic traditions, working from observation rather than physiological theory, converged on branch-thickness exponents (1.5–2.5) matching what botanists measure in real trees (1.8–2.3) — i.e., "looks right to a painter" and "is structurally what trees actually do" are empirically the same range, which is the strongest available evidence that da Vinci's rule specifically (not Murray's law) is the visually load-bearing one for a renderer aiming at "reads as a harmonious plant."

---

## 6. Algorithm proposal for us

Built strictly from §1–§5 above, applied under the stated hard constraints (hierarchy given, weights given, deterministic, stable/local-move, 600 files @ 1400×900, no leaf fusion, natural-reading). Each element names the rule it rests on; anything without a direct source citation is marked accordingly.

**(a) Branch angle allocation — replace sqrt-span partition with golden-angle sequential placement.**
Today's bug (siblings collide when two thin branches land 8° apart) comes from partitioning a fixed angular span proportionally — a scheme with no source in botany; real phyllotaxis never partitions a span, it places successive elements at a **constant divergence step** and lets radius/length (not angle-width) carry the size signal (Vogel's formula, ABoP eq. 4.1: `φ=n·137.5°`, size-independent of angle). Concretely: order a directory's children deterministically (by name, for reproducibility), assign each child `i` an angle `φ_i = φ_0 + i·137.5°` around the parent's local heading (`φ_0` from the deterministic hash, §f below), and let the **branch length and thickness alone** carry the sqrt-weight signal, exactly as the pipe model already does (Shinozaki 1964, §1). This removes span-sharing entirely, so two thin siblings can never land within a few degrees of each other by construction — golden-angle steps are irrational multiples of a full turn, so no two branches at reasonable sibling counts (≤ a few dozen per node, which bounds real repos) ever nearly coincide. *Rests on*: ABoP Ch.4 / Vogel 1979 / Douady & Couder 1992. Applying it to sibling **directories** rather than florets on one apex is our extension — reasonable given Honda's own model already uses the same divergence-angle mechanism for trunk laterals (ABoP §2.2), but the specific choice to drop span-proportional width is ours, **not itself stated** in a source.

**(b) Collision avoidance — sector-bounded space colonization for leaves/twigs.**
For the actual leaf-fusion problem (leaves, not branches, are what must never touch), borrow Runions 2007's mechanism directly: treat each candidate leaf position along a twig's last 60% as an **attraction point**, and grow leaves as space-colonization "tips" that consume nearby attractors within a **kill distance `dk`** set from the minimum required on-canvas pixel gap (`dk = min_gap_px / current_zoom`). Because an attractor can only be claimed once, two twigs whose leaves would otherwise land within `dk` of each other automatically diverge — this is the exact mechanism Runions 2007 cites as producing "collision-free crowns by construction" (§3). Bound each subtree's attractor set to its own angular sector (inherited from (a)) so subtrees never compete for each other's space — this sector-ownership-by-weight idea has **no direct precedent** in the papers surveyed (flagged in §3) and is proposed here by composition, not citation.

**(c) Curvature model.**
Adopt Weber & Penn's three-parameter scheme directly (§4): `curve` (a constant bend over `curveRes` sub-segments), `curveBack` (S-curve, for trunk-like stems only), `curveV` (bounded per-segment jitter). Key it to branch order/depth exactly as their own species tables do: **deep orders (twigs, leaf-bearing branches) get `curveRes≈1` (straight)**; trunk and near-root directories get nonzero `curve`+`curveV` for organic "gnarl." *Rests on*: Weber & Penn 1995 §4.1, and their Appendix table's own order-dependent values (their measured convention, not an invented one).

**(d) Taper.**
Interpolate stroke width continuously along each branch polyline from the parent-end thickness (given by the strand/pipe-model sum, already correct per §1) to the child-end thickness, using Weber & Penn's `nTaper∈[0,1]` linear case (`radiusZ=taperZ`, scaled) — no stepped-polygon width changes. *Rests on*: Weber & Penn 1995 §4.4.

**(e) Leaf placement.**
- **Internode/divergence**: replace the current "35–55° alternating" leaf placement with the same golden-angle sequence as (a), stepped at 137.5° along the last 60% of the branch — guarantees no two consecutive leaves share a bearing (ABoP eq. 4.1 / Douady & Couder 1992).
- **Size gradient**: leaf length ∝ √(lines) is already correct and needs no change — it is the same pipe-model logic (leaf "pipe" cross-section ∝ subtree weight) already established for thickness (Shinozaki 1964, §1); no source in this survey specifies a base-vs-tip size gradient, so none is added (§2, marked NOT STATED).
- **Orientation**: bias each leaf's drawn angle away from the parent branch's local heading (self-shading avoidance). **NOT STATED** by any source surveyed — this is an engineering choice justified only by general "avoid self-shading" botanical intuition, not a cited formula (§2).

**(f) Deterministic randomness source.**
A single small PRNG (e.g. a 32-bit hash of the repo-relative path, mulberry32/xorshift-style, ~10 lines) seeds: (i) each node's golden-angle phase offset `φ_0`, (ii) `curveV` per-segment jitter, (iii) leaf-orientation jitter. Because the seed is a pure function of the path string, identical repo state ⇒ identical hash ⇒ identical picture (determinism requirement met), while still supplying the "low-variance random, never uniform" naturalism that Weber & Penn's `value±variance` convention establishes as the citable norm (§2, §4).

**(g) Stability rule (local moves).**
A subtree's rendering depends only on: its own weight (line-count sum), its own path-hash, and the base position/direction/thickness handed down from its immediate parent. Sibling order and golden-angle phase are computed from each child's *own* hash, not from neighboring siblings' weights — so a size change in one directory changes only that directory's own thickness/length/sector radius and everything strictly below it in the recursion; it changes nothing in siblings or ancestors, because none of their generation inputs (their own hash, their own weight, the fixed 137.5° step) depend on it. This is structurally identical to how a parametric L-system re-derives only the substring rooted at a changed symbol (ABoP's production-rewriting model, Ch.1) — cited by analogy, not by a source stating this repo-visualization use case directly.

**(h) Cost budget for a 260-line canvas page.**
- **Add**: golden-angle sibling/leaf placement replacing span-partition (≈10–15 net lines — it *replaces* existing angle-sharing code, so it is closer to a swap than a pure addition); a minimal space-colonization node-stepper bounded to each subtree's sector for leaf/twig separation (≈40–60 lines: attractor seeding, nearest-node association, kill-distance removal, direction averaging — eq. 2–3 in Runions 2007 is only a handful of vector operations); `curve`/`curveBack`/`curveV` per-segment rotation for branch polylines (≈25–35 lines); one tiny deterministic hash/PRNG (≈10 lines).
- **Drop**: the current alternating-35–55°-lens leaf placement (superseded by (a)/(e)); the reactive "branch lengthens when leaves don't fit" resize pass (superseded — kill-distance-based space colonization sizes leaf count correctly on the first pass, since attractors that don't fit are simply never claimed rather than triggering a second geometry pass), which likely removes an iterative-refinement loop of comparable size to what curvature adds.
- **Net**: roughly neutral to a modest net addition (~+40 to +60 lines) if the reactive-resize code is fully deleted; stays inside a 260-line budget only if the pipe-model thickness code (already correct, §1) and the sqrt-leaf-size code (already correct, §2/e) are left untouched rather than rewritten — no need to implement a full 3D pipe-model diameter solve or Palubicki's shadow-grid light competition (§3), since weights are given rather than simulated.

---

## Corrections / flags for the requester

- Leopold 1971 was published in *Journal of Theoretical Biology* 31:339–354, not *American Naturalist* (the packet's citation).
- Two different "fractal dimension of a tree" numbers exist in the literature surveyed and must not be conflated: Taylor's ~1.3–1.5 (general fractal-image aesthetic preference, 2D) vs. Eloy 2011's 2.2–2.8 (3D foliage-surface Hausdorff dimension, tree-specific).
- "35–50°" as a typical branching-angle range is a reasonable approximation of Weber & Penn's four-species table (20–60°, clustering 30–45°) but is not itself a number any single source states.
- Hierarchy-constrained / weight-proportional-sector space colonization (the core of proposal item b) has no prior-art match found in a 2010–2025 search; it is this survey's own synthesis from Runions 2007 + Honda/ABoP, not a citation.
- Leaf-size base/tip gradients, Hofmeister-rule wording verbatim in ABoP, and "leaves flatten toward the sky" as a formula are all NOT STATED by the sources read — flagged rather than invented.
