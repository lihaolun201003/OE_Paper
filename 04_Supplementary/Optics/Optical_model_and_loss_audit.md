# Optical loss accounting and finite-library optimization

**Internal research draft — Not for submission**

This supplement separates the historical crossing study from the common-model comparison of routed boards. All results concern the same 1,024 prescribed connections. Values in decibels are model predictions from archived calculations. The additional calculations here use existing geometry, component records, solver outputs and integer certificates. The [evidence map](source_map.csv) identifies the original files. The [numerical supplement](RSoft_mesh_convergence.md) reports the tests that limit the interpretation of these predictions.

## 1. The quantity being optimized

The assumed glass waveguide has a 7 μm × 7 μm square step-index core, core index 1.5065, cladding index 1.5000 and vacuum wavelength 1.310 μm. Each calculation starts with fundamental excitation. The primary receiver detects the fundamental spatial mode. In the v3 scalar calculation the secondary receiver sums the powers in the fundamental and two odd spatial modes. The latter is labeled `guided` in the files. The scope is a single scalar basis. The six vector eigenstates of the isolated straight guide and the relative vector projections used in the historical crossing study have separate definitions.

Let $P_q$ denote power in receiver $q$, with $q=0$ for the fundamental and $q=3$ for the three scalar spatial modes. For a device $D$ and a companion straight reference $A$, the local excess charge is

$$
c_q=-10\log_{10}\left(
\frac{P^{\mathrm{out}}_{q,D}/P^{\mathrm{in}}_{q,D}}
     {P^{\mathrm{out}}_{q,A}/P^{\mathrm{in}}_{q,A}}
\right).
$$

With equal launch readings this reduces to the ratio of the two exit powers. Window power serves as a third diagnostic. A decrease in fundamental power can include transfer to higher modes even when most of the guided power is retained. The model does not equate every decrease to radiation.

For channel $i$ the v3 additive estimate is

$$
L_{i,q}=\alpha \ell_i/10
 +\sum_{p\in\mathcal P_i}c_{p,q}
 +\sum_{v\in\mathcal V_i}c_{v,q}
 +\sum_{t\in\mathcal T_i}c_{t,q}
 +\sum_{a\in\mathcal A_i}c_{a,q}.
$$

Here $\ell_i$ is the full three-dimensional centerline length in mm. The assumed straight-guide attenuation $\alpha=0.05$ dB/cm contributes $0.005\ell_i$ dB exactly once. The four sets collect contiguous planar arc groups, complete ordinary vertical transitions, complete spatial parts and directed same-plane crossing events. Internal arcs of a spatial part receive no separate transition or planar charge. A path with no same-plane crossing has an empty final sum. No coupling, connector, packaging or detector penalty has been added.

Each reported board mean gives all $N=1024$ channels equal weight. Three different summaries are retained.

$$
\bar L_q=\frac{1}{N}\sum_iL_{i,q},\qquad
\bar T_q=\frac{1}{N}\sum_i10^{-L_{i,q}/10},\qquad
L_{\mathrm{eq},q}=-10\log_{10}\bar T_q .
$$

The first is the arithmetic mean of channel losses in dB. The second is the mean transmitted power fraction for equal launched powers. The third expresses that fraction in dB. Quantiles use linear interpolation at zero-based position $(N-1)p$ in the sorted losses. All quantiles, means and maxima refer to the full specified set of channels. There is no sampling model for a population of boards.

## 2. Version boundaries

| Evidence | Fixed geometry or comparison | Meaning of the recorded fundamental mean |
|---|---|---|
| Historical v1 | Variable-radius board, denoted VR | 1.063450 dB under the original tabulated budget |
| Historical candidate v2 hybrid | VR and the earlier loss-aware layout, denoted LA | 1.040237 and 1.022488 dB with the historical angle model |
| Released v3.0 | VR, seven zero-crossing layouts and four other historical crossing layouts | VR gives 1.039970 dB under the common component rules |
| Released v3.0 with complete-path selection | O0, O1, O2 and additional designs | The optical comparison uses the same released component costs across selections |

The [historical replay](data/v1_v2_frozen.csv) records the model version. The [v3 board table](data/v3_boards.csv) records both receiver definitions. The older LA geometry lacks a v3 release entry for its crossing environment. Its historical total is excluded from v3 rankings. The v3 release identifier is `e9629879503dfdd9ee49d91f2e7c95dfa7af3d15cdacd8f13f3315b8c0c18379`. The archived optical check precedes construction of the integer cost table. Later monitor results remain diagnostic.

The older loss-aware code in `OLD/study.py` calls the historical calculation for actual crossing and intrinsic route terms. The v3 calculation reads component identifiers from route recipes, then prices complete variants in `V3/scripts/opt_problem.py` using `V3/scripts/board.py`. Consequently these are two distinct experimental comparisons. Their records establish neither a single end-to-end executable nor a common optical objective across the entire development history.

## 3. Why more crossings can cost less in the historical comparison

In the v2 hybrid, complete 15 mm radius biarcs use the historical height table. The planar term uses the largest absolute observed per-length loss at the specified radius, taking the larger neighboring value for an interior unsampled radius. For the two layouts in this section the crossing proxy uses a shape-preserving piecewise cubic interpolant through BeamPROP data for $5^\circ\leq\theta<40^\circ$. Above and including $40^\circ$ it uses a FullWAVE fit through $90^\circ$,

$$
c_0(\theta)=0.0289155753+0.0469026824[\csc(\theta)-1]\quad\mathrm{dB}.
$$

The archive uses a 0.25 μm BeamPROP grid for the first segment and a 0.18 μm FullWAVE grid for the second. At $40^\circ$ the left limit is 0.037185 dB and the selected branch gives 0.054981 dB. The [mesh study](RSoft_mesh_convergence.md) shows why the discontinuity and solver configuration matter. The parameters above are rounded for display. The [replay](verify_legacy.py) reads the original coefficients.

| Historical fundamental quantity | VR | LA |
|---|---:|---:|
| Physical crossing events | 1,266 | 1,296 |
| Distinct crossing channel pairs | 1,214 | 1,251 |
| Events at or below 20° | 73 | 40 |
| Logical height changes | 1,950 | 1,976 |
| Summed path length (m) | 155.054228 | 155.391320 |
| Mean propagation (dB) | 0.757101 | 0.758747 |
| Mean planar contribution (dB) | 0.000009 | 0.000010 |
| Mean transition contribution (dB) | 0.151593 | 0.152469 |
| Mean crossing contribution (dB) | 0.131534 | 0.111262 |
| Mean total (dB) | 1.040237 | 1.022488 |
| P95 (dB) | 1.610495 | 1.566932 |
| Maximum (dB) | 2.331180 | 2.299720 |

Each physical crossing charges both channels. With $n$ physical crossings and a mean charge $c$ per directed arm, the board contribution is $2nc/N$. From VR to LA, $c$ falls from 0.053196 to 0.043955 dB. A symmetric decomposition of the difference gives

$$
\Delta C=\frac{(n_2-n_1)(c_1+c_2)}{N}
        +\frac{(n_1+n_2)(c_2-c_1)}{N}
        =0.002846-0.023118=-0.020272\ \mathrm{dB}.
$$

The crossing contribution falls by 15.41%. Events at or below 20° account for 79.64% of this saving. Longer paths and the changed transition mix offset part of the benefit, leaving a mean reduction of 0.017749 dB. These quantities follow from the [two boards](data/v2_pair.csv), [angle classes](data/v2_angle_bands.csv) and [decomposition](data/sensitivity_checks.json). They give an accounting identity for the observed layouts. This decomposition cannot isolate the effect of a single routing operation.

**Sensitivity to the historical model.** The [nine paired checks](data/v2_bridge.csv) combine attenuation values of 0.03, 0.05 and 0.07 dB/cm with linear bridges of half-width 0°, 2° or 5° around 40°. Zero width retains the original jump. All nine give a smaller mean for LA, by 0.016689 to 0.018408 dB.

**Additional angle-only calculation for this audit.** Applying the same 75-node v3 straight-crossing interpolant to both historical angle lists gives 0.077967 dB for VR and 0.058324 dB for LA. These are angular contributions only. For node $j$ the weight $w_j=2\sum_e\lambda_{ej}/N$ uses the interpolation weight of each physical event $e$. With $d_j=w_{j,\mathrm{LA}}-w_{j,\mathrm{VR}}$, the shared-node contrast is $\sum_j d_j c_j$. Allowing each node to vary independently over its recorded half-width, clipping negative charges to zero and sharing a given node price between the layouts, gives −0.037872 to +0.000198 dB. Thus even the sign of this angular contrast can change in the constructed range. The [weights](data/angle_only_diagnostic.csv) and [calculation](data/legacy_checks.json) make the assumptions explicit. This calculation supplies no new complete LA budget and no probability of reversal.

### 3.1. Can the old LA board be scored directly with v3?

The [registry check](verify_domain.py) reconstructs the v3 geometry representation by combining contiguous flat segments at the same height and retaining the original transitions. As a positive control, all 1,024 VR route digests, 1,479 planar occurrences, 1,950 vertical occurrences and 2,532 crossing-arm counts agree with the v3 recipe and crossing files.

LA uses 1,476 planar groups with 96 distinct keys. [Eleven keys are missing](data/la_missing_planar_keys.csv), affecting thirteen occurrences on thirteen routes. The 1,976 ordinary vertical transitions are all covered. Thus 1,011 routes have complete noncrossing terms. The [coverage table](data/vr_la_registry_coverage.csv) also records 2,592 crossing arms on 658 LA routes. The frozen crossing table contains five board contexts and excludes LA. Even among the 750 LA routes whose canonical geometry matches VR, 101 have a different multiset of crossing neighbors. Counting both neighbor identifier and angle rounded to six decimal places changes this figure to 240. The [per-route check](data/vr_la_registry_by_route.csv) shows why copying a VR crossing total from an unchanged channel would be invalid. No missing group has been replaced by zero or by a neighboring key.

## 4. Common v3.0 accounting

The release contains 13,597 registered components. The 13,414 planar arc groups use an independent scalar field solver with sampled BeamPROP checks. Ten ordinary transitions use Cartesian BeamPROP. The remaining 173 spatial parts use a transported frame and the finest available primary BeamPROP result at release. The [grid supplement](RSoft_mesh_convergence.md) gives coverage and limitations.

The planar lookup merges adjacent arcs of equal signed curvature, mirrors the entire group to put the first curvature in a common orientation and retains subsequent relative signs. The keys use arc length rounded to nine decimal places in mm and curvature to twelve in inverse mm. A straight segment or a spatial part ends a group. Ordinary vertical lookup uses absolute height at 15 mm radius. The spatial lookup matches the complete archived part by its canonical JSON digest. An unsupported geometry has no assigned price.

For the five frozen crossing layouts, 15,616 physical events produce 31,232 directed entries. Interpolation between adjacent 5°–90° straight-crossing nodes uses the archived acute angle and linear weights in dB. A curved arm inherits the straight proxy at that angle. Crossing aggregates are indexed by frozen board and route, with a geometry hash. Changing a neighbor invalidates that aggregate.

The [independent summation](verify_budgets.py) checked the release and input hashes, the directed arms, all 12 × 1,024 frozen recipes and 9,427 complete library variants in both receiver scopes. The maximum difference in a reconstructed total was $4.45\times10^{-16}$ dB or less. This checks arithmetic and provenance. It does not establish predictive accuracy. The [audit record](data/budgets_checks.json) includes 172 board–receiver rows across 86 identifiers, including repeated geometries such as O0 and Z1778.

### 4.1. Component budgets

Each entry after length is the mean fundamental loss in dB. “Spatial” combines skew turns, through ramps and long ramps. Row sums can differ from the totals because displayed components are rounded.

| Board | Lifts | Crossings | Length (m) | Propagation | Planar | Vertical | Spatial | Crossing | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| VR | 1,950 | 1,266 | 155.054 | 0.757101 | 0.053344 | 0.151558 | 0 | 0.077967 | 1.039970 |
| Z8204 | 8,204 | 0 | 157.457 | 0.768834 | 0.053879 | 0.498118 | 0 | 0 | 1.320832 |
| Z2188 | 2,188 | 0 | 127.410 | 0.622118 | 0.061447 | 0.154427 | 0.000696 | 0 | 0.838688 |
| Z2177 | 2,177 | 0 | 127.409 | 0.622113 | 0.061083 | 0.152875 | 0.001879 | 0 | 0.837949 |
| O0 = Z1778 | 1,778 | 0 | 126.057 | 0.615511 | 0.060806 | 0.125503 | 0.002293 | 0 | 0.804113 |
| O1 | 1,778 | 0 | 126.162 | 0.616025 | 0.054391 | 0.123366 | 0.001680 | 0 | 0.795461 |
| O2 | 1,778 | 0 | 126.162 | 0.616024 | 0.054392 | 0.123426 | 0.001680 | 0 | 0.795522 |
| O3 | 1,815 | 0 | 126.176 | 0.616093 | 0.053692 | 0.122590 | 0.000742 | 0 | 0.793116 |

Z8204 incurs 0.346560 dB more ordinary transition loss than VR. Removing the 0.077967 dB crossing term offsets only part of this increase. The net mean rises by 0.280862 dB. In contrast, O0 lowers the mean by 0.235857 dB relative to VR. Shorter paths contribute 0.141590 dB and the absence of same-plane crossings contributes 0.077967 dB. The changes in all other components sum to the remaining difference. The comparisons share the [same receiver and catalog](data/v3_boards.csv).

The controlled Z2177 versus Z2188 comparison changes the mean by −0.000738 dB and reduces the number of height changes by eleven. The [matched component tests](data/matched_turns.csv) support a local contribution from concurrent turning and elevation change. The larger Z8204 versus Z2177 difference also includes changes to the rest of the layout.

### 4.2. Receiver and distribution checks

The mean, median, P95, P99, maximum and equivalent loss below use the fundamental receiver. The final column uses the three-mode receiver. Losses are in dB and $\bar T_0$ is a fraction.

| Board | Mean | Median | P95 | P99 | Maximum | $\bar T_0$ | $L_{\rm eq,0}$ | Three-mode mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| VR | 1.039970 | 1.017138 | 1.536697 | 1.842723 | 2.340355 | 0.789273 | 1.027728 | 0.978662 |
| Z8204 | 1.320832 | 1.313413 | 2.180816 | 2.527050 | 3.041338 | 0.742730 | 1.291692 | 1.204077 |
| O0 | 0.804113 | 0.814591 | 1.182587 | 1.272807 | 1.427206 | 0.832430 | 0.796521 | 0.742492 |
| O1 | 0.795461 | 0.815812 | 1.177897 | 1.279304 | 1.422803 | 0.834039 | 0.788135 | 0.739644 |
| O2 | 0.795522 | 0.815812 | 1.177897 | 1.285766 | 1.394421 | 0.834029 | 0.788189 | 0.739690 |
| O3 | 0.793116 | 0.815812 | 1.170861 | 1.251670 | 1.394421 | 0.834466 | 0.785913 | 0.738859 |

O2 improves the mean, P95 and maximum over O0, while its median and P99 rise. Relative mean received power increases by about 0.192%, obtained from the ratio of the two linear means. Of 452 changed route hashes, 336 channels improve and 109 worsen. Seven changed routes differ by at most $10^{-9}$ dB. These are deterministic comparisons of the same connections. The [route totals](data/v3_route_totals.csv) and [paired differences](data/v3_contrasts.csv) preserve the full distributions.

## 5. Finite-library objectives and certificates

Let $J_i$ be the complete routes for connection $i$. Each binary variable $x_j$ selects one entire route. Each connection must satisfy $\sum_{j\in J_i} x_j=1$. For each incompatible pair $j,k$, impose $x_j+x_k\leq1$. The 9,427 candidates from 24 input boards have 62,871 archived pairwise conflicts represented by 15,438 cliques. Each clique allows at most one choice. The geometry supplement checks the conflict evidence separately.

The integer cost $c_j$ rounds each nominal fundamental loss to units of $10^{-9}$ dB, and $h_j$ counts its logical height changes. The basic optical objective minimizes $\sum_jc_jx_j$. A lift cap adds $\sum_jh_jx_j\leq H$. A peak threshold removes candidates above that threshold. The bound

$$
M^*\geq \max_i \min_{j\in J_i}c_j=1\,394\,420\,792
$$

holds even when all pair conflicts are relaxed. Channel 610 gives the bound. O2 attains it at $H=1778$, which proves the first stage of the peak-first selection. The second stage minimizes the sum while retaining this peak. O1 minimizes the sum under the same lift cap without the peak constraint. O3 removes the cap and happens to attain the same peak lower bound. O0 is the archived geometry reference. Its lift certificate addresses a separate objective.

| Selection | Cap | Admissible columns before compatibility pruning | Rounded sum, lower = upper | Mean (dB before rounding) | Maximum (dB before rounding) |
|---|---:|---:|---:|---:|---:|
| O1 | 1,778 | 9,427 | 814,552,422,005 | 0.795461 | 1.422803 |
| O2 | 1,778 | 9,415 | 814,614,351,730 | 0.795522 | 1.394421 |
| O3 | None | 9,427 | 812,151,009,593 | 0.793116 | 1.394421 |
| E2 | 1,778 | 9,140 | 815,965,375,920 | 0.796841 | 1.394421 |

E2 applies the O2 objective after excluding the 276 candidate paths that contain a planar group without a fine-grid value. The peak threshold removes another eleven options from that restricted set. O1 and O2 each use 41 routes with such guarded prices. E2 preserves a mean benefit of 0.007272 dB over O0. Its remaining component uncertainties still apply.

**Independent integer check.** The [replay program](verify_certificates.py) associates every variant with its canonical route hash and confirms that each selected materialized geometry matches its chosen variant. It verifies clique coverage, applies nonnegative integer combinations of existing inequalities with downward rounding, and checks implied incompatibilities by domain elimination. In a branch node, a candidate can be removed if it conflicts with every remaining choice of another connection. Every split partitions the solutions into those containing the chosen candidate and those excluding it.

At a leaf let $D_i$ be the retained candidates, $Ax\leq b$ the available valid inequalities, $w$ nonnegative integer multipliers, and $S$ their common scale. A lower bound on the integer sum is

$$
B=\left\lceil
\frac{\sum_i\min_{j\in D_i}(S c_j+\sum_r w_r A_{rj})-\sum_r w_r b_r}{S}
\right\rceil .
$$

For any feasible assignment, adding $w^\mathsf{T}(Ax-b)$ cannot raise the scaled objective. Taking each connection’s independent minimum can only reduce this value further. The ceiling is valid for integer objectives. The smaller of the two child bounds applies to their parent. For O2 the replay checks 23 rounded cuts and two priced leaves. The resulting lower bound equals the feasible sum. See [integer certificates](data/integer_certificates.csv) for the twelve independently replayed sum objectives and [channel 610](data/route610.csv) for its eleven candidates.

Rounding can change any selected mean by at most $5\times10^{-10}$ dB. The nine decimal places are a bookkeeping choice. All optimality statements depend on the finite route set, the checked constraints and the frozen surrogate. They do not bound new continuous geometries or establish an experimentally resolvable optical difference.

### 5.1. How the peak changes

| Channel 610 | Signed height steps (μm) | Length (mm) | Propagation (dB) | Planar (dB) | Ordinary transitions (dB) | Total (dB) |
|---|---|---:|---:|---:|---:|---:|
| O0 | −300, +100, +200 | 211.023505 | 1.055118 | 0.063911 | 0.308178 | 1.427206 |
| O1 | −300, +100, +200 | 210.426568 | 1.052133 | 0.062492 | 0.308178 | 1.422803 |
| O2 | −300, +250, −50, +100 | 208.974570 | 1.044873 | 0.063910 | 0.285638 | 1.394421 |

On [channel 610](data/peak_route_610.csv), O2 adds a transition yet lowers the transition sum by 0.022540 dB. The prices for the 250 and 50 μm heights together are lower than the 200 μm price. Shorter length contributes another 0.010245 dB. The [complete lift changes](data/lift_changes.csv) show eleven routes gaining one lift each and eleven losing one each. The other 1,002 keep the same count. At board level, the main mean benefit of O2 over O0 comes from planar groups (−0.006414 dB), followed by ordinary transitions (−0.002078 dB). A 0.000513 dB propagation increase offsets part of the savings.

## 6. Which differences survive the tested alternatives?

For a contrast $A-B$, let $d_j$ be its signed difference in occurrences of catalog entry $j$. Entries shared by both designs use the same price. Each frozen crossing aggregate has its own board–route key. For local engineering limits $l_j,u_j$, the lower stress value is

$$
\Delta_{\min}=\Delta_{\rm prop}+\frac{1}{N}\sum_j\min(d_jl_j,d_ju_j).
$$

Replacing min by max gives the upper value. These extrema reflect a specified set of local price changes. The tests omit additional errors from field history, simultaneous excitation and correlated process variation.

| Fundamental mean contrast A − B | Nominal (dB) | Shared lower (dB) | Shared upper (dB) |
|---|---:|---:|---:|
| Z8204 − VR | +0.280862 | +0.161445 | +0.337040 |
| VR − O0 | +0.235857 | +0.185169 | +0.349942 |
| Z2177 − Z2188 | −0.000738 | −0.000900 | −0.000586 |
| O1 − O0 | −0.008652 | −0.015677 | −0.002118 |
| O2 − O0 | −0.008591 | −0.015623 | −0.002060 |
| O2 − O1 | +0.000060 | −0.000053 | +0.000166 |
| E2 − O0 | −0.007272 | −0.013438 | −0.000701 |

O2 differs from O1 at only twelve route hashes. The [shared-price calculation](data/v3_contrasts.csv) allows their mean ordering to reverse. Only comparisons whose interval stays on one side of zero preserve their ordering under this price model. For O2 minus O0 the interval remains negative when the same attenuation coefficient is varied from 0.04 to 0.06 dB/cm, giving −0.015725 to −0.001957 dB.

A separate [22-profile comparison](data/profiles_22.csv) uses archived nominal, continuous-field and perturbed costs. O2 has a lower mean than O0 in all 22 profiles, yet its peak is higher in eleven of them. The largest increase is 0.063263 dB in `h28w_width_plus`, where channel 421 sets the peak. R0 constrains all 22 peaks to their O0 values or below. Its nominal mean is 0.795475 dB and its nominal peak is 1.427206 dB. The frequency of a reversal in this deliberately chosen set has no probability interpretation.

The [additional R3 and R4 comparison](data/robust_profiles_32.csv) uses a restricted set of 8,318 options with the 22 profiles and ten locally evaluated process perturbations. R3 minimizes nominal mean subject to those peak limits. R4 targets the largest scenario mean difference from O0. The smallest observed mean benefit increases from 0.000074 dB for R3 to 0.002554 dB for R4. [This audit](verify_sensitivity.py) recomputes the selected R4 scenario values and checks the recorded certificate hashes. The two full R4 lower-bound trees are outside this independent replay. R4 also raises 200 individual nominal channel losses. Its shared-price mean interval relative to O0 spans −0.007796 to +0.002349 dB. A guarantee for the specified scenarios cannot be extended to arbitrary process errors.

The [numerical supplement](RSoft_mesh_convergence.md) places these differences alongside full-route discrepancies, unresolved crosstalk and a local registration counterexample. Those checks are essential before interpreting any nominal dB advantage as a device-level gain.
