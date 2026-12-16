# RSoft grid tests, receiver checks and model limits

**Internal research draft — Not for submission**

The central numerical question is whether a reduction in the additive loss estimate survives changes in discretization, excitation, receiving modes and propagation history. The archive supports a conditional comparison. Several selected channels exhibit differences larger than the board-mean changes being optimized. This supplement reports those differences as well as the passing controls. The [loss model](Optical_model_and_loss_audit.md) defines the objectives. The [evidence map](source_map.csv) identifies the original records.

## 1. Scope and direct checks of solver outputs

The optical assumptions are a 7 μm square step-index guide, core and cladding indices 1.5065 and 1.5000, and a vacuum wavelength of 1.310 μm. BeamPROP 2020.03 propagates a scalar field on two transverse coordinates. The nominal material attenuation is added separately. FullWAVE time-domain sections test selected short crossings. No calculation in this supplement propagates a joint vector field over all 1,024 routes, and no measured device data enter the reported comparisons.

**Straight-guide mode.** The displayed mode data are drawn from the native FemSIM file `out_sz.m00`, containing the axial Poynting component $S_z$. The 193 × 193 field spans ±24 μm on both axes at 0.25 μm spacing. Reading the file in its original x-major order reproduced all 9,409 values of the 97 × 97 crop from −12 to +12 μm. The effective index from the header is 1.503744364. The associated isolated-guide record lists six vector states above the cladding index, including the two nearly degenerate fundamental states. The guide supports higher-order fields. A normalized rendering should use $S_z/\max S_z$ and retain a length scale. The [direct checks](data/native_checks.json) and [file hashes](data/native_sources.csv) identify the specimen.

**Launch.** An archived diagnostic changed the requested mode within a local launch block. The fundamental, odd and Gaussian requests produced the same initial field hash and a fundamental overlap power of 0.9963838. In the global file-launch tests, replacing the requested file moved the dominant overlap to the intended mode, above 0.99999 in both tests. The checked nominal decks specify `LAUNCH_FILE` with `basis0.dat`. The historical results with a different launch convention remain separate.

**Power.** For the moving-frame and straight-crossing records, the straight reference is sampled at the device exit station. The two launch powers agree. For the Cartesian biarcs, the matched straight guide represents the path length, and the two longitudinal exit coordinates may differ. Input and output powers are read separately for the device and reference. The projection channels record $P_0$, window power, $P_x$ and $P_y$. The three-mode receiver uses $P_0+P_x+P_y$. Each excess loss is the negative tenfold base-ten logarithm of the device transmission divided by its straight-reference transmission. A window-power change does not by itself distinguish radiation from numerical dissipation.

[Direct monitor replay](verify_native.py) used 609 moving-frame comparisons, 189 straight-crossing comparisons and ten Cartesian biarc comparisons. The 808 comparisons share 43 distinct references. All 851 raw monitor files were matched to execution-record hashes. All three receiver calculations reproduced the archived values at the recorded precision. The [endpoint table](data/native_endpoints.csv) includes each input, exit, reference row, source path and digest. A [second replay](verify_controls.py) inspected 703 design decks for grid and launch settings, read 20 compact FullWAVE transient files and verified additional whole-route and late-grid monitors. These are checks of existing solver outputs. There were no new RSoft jobs.

## 2. Spatial propagation and the meaning of a grid pass

The spatial model follows the centerline $\mathbf r(s)$ in arc length $s$. The transverse axes $\mathbf e_x,\mathbf e_y$ are parallel transported. With signed inward curvature components $\kappa_x,\kappa_y$ and transverse coordinates $x,y$ in consistent units, the scale factor and the implemented scalar index approximation are

$$
h=1-\kappa_x x-\kappa_y y,\qquad
n_{\mathrm{model}}(x,y,s)\simeq n(x,y)-1.503(\kappa_x x+\kappa_y y).
$$

The native deck superposes the square core and a linear gradient. The field is carried through all turns and internal straight sections of a given part before projection. This retains phase across that part. The additive route model subsequently combines isolated part losses. The equivalent-index approximation, forward propagation and transported orientation of the square are physical assumptions. A mesh test of this equation does not validate arbitrary twist, polarization or back-reflection.

### 2.1. BeamPROP grids

The [deck settings](data/native_grid_settings.csv) show equal x and y cell spacing. The moving-frame primary series and ordinary Cartesian transitions use `pade_order = 1` and `pade_order_denominator = 0`. Straight crossings use the wide-angle ADI Padé (2,2) setting. An archived solver-selection control found that `pade_form = PADE_DIRECT` leaves the default unchanged on this installation. A true Direct setting requires `wa_solve`. Labels containing “direct” alone cannot establish which solver ran.

| Moving-frame level | Transverse spacing (μm) | Axial step (μm) | Half-width (μm) | Use |
|---|---:|---:|---:|---|
| C | 0.350 | 1.000 | 24.5 | Initial comparison |
| M | 0.250 | 1.000 | 24.0 | Common nominal grid |
| F | 0.250 | 0.500 | 24.0 | Axial refinement |
| U | 0.200 | 0.500 | 26.0 | Transverse and window change |
| X | 0.175 | 0.375 | 24.5 | Selected additional checks |
| Z | 0.125 | 0.250 | 24.0 | Selected later checks |

The usual moving-frame setup has 100 μm entrance and exit straight sections and a simple transparent boundary. M to F isolates the axial step. F to U changes both transverse sampling and window width. Changing several quantities together precludes a simple estimate of convergence order. Additional tests vary the window, boundary, launch location and reference length on subsets. A control is counted only where the archive contains it.

### 2.2. Decision rule and actual coverage

The [recalculation](verify_components.py) checks each of 199 structures under two receiver definitions. It uses the released grid sequence and the archived field and monitor diagnostics. First, an adopted charge at or below the metering variation is unresolved. The metering variation is the larger of the normalized field reprojection difference and the longitudinal monitor variation. Otherwise the screen fails if excess linear power exceeds $5\times10^{-4}$, a recorded same-grid control exceeds 0.005 dB, or a tested refinement step from M onward exceeds 0.005 dB. Among the remaining structures, those with C, M, F and U pass the tested grids. Incomplete series are candidates. A later small refinement never erases an earlier failure.

The 0.005 dB threshold is an archived numerical screening rule. It carries no statistical confidence level and supplies no universal physical error bound. Disagreement with the independent scalar solver is reported separately from the within-BeamPROP screen.

| Set | Number | C | M | F | U | X | Fundamental pass | Candidate | Unconverged | Three-mode pass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Registered spatial parts | 173 | 42 | 173 | 46 | 42 | 9 | 30 | 131 | 12 | 37 |
| Traditional controls | 11 | 11 | 11 | 11 | 11 | 3 | 8 | 0 | 3 | 8 |
| Spatial parts plus controls | 184 | 53 | 184 | 57 | 53 | 12 | 38 | 131 | 15 | 45 |
| Priority subset of these 184 | 49 | 49 | 49 | 49 | 49 | 10 | 38 | 0 | 11 | 45 |
| Additional planar anchors | 5 | 5 | 5 | 5 | 5 | 0 | 5 | 0 | 0 | 5 |
| Additional vertical frame anchors | 10 | 10 | 10 | 10 | 10 | 0 | 9 | 0 | 1 | 9 |

The priority subset comprises 17 Z1778 parts, 21 Z2177 parts and eleven traditional controls. It overlaps the preceding groups. The five planar and ten vertical anchors are separate. The 184 spatial comparisons have no Z value in the frozen main table. Later observations are listed in [post-freeze grids](data/postfreeze_grids.csv). One later Z observation for part `7a6d4befd1a35f7ebd51` is 0.005377 dB above the frozen X result for the fundamental receiver. The nominal charges and proofs retain the release values.

| Priority comparison | Fundamental within 0.005 dB | Largest absolute difference (dB) | Three-mode within 0.005 dB | Largest absolute difference (dB) |
|---|---:|---:|---:|---:|
| M to F | 49/49 | 0.000858 | 49/49 | 0.000522 |
| F to U | 41/49 | 0.019062 | 47/49 | 0.009196 |
| U to X | 10/10 | 0.003937 | 10/10 | 0.002234 |
| Maximum same-grid control | 46/49 | 0.018588 | 47/49 | 0.018155 |
| Adopted value versus independent scalar F | 22/49 | 0.038658 | 39/49 | 0.022072 |

The [structure-level grades](data/grid_components.csv), [counts](data/grid_counts.csv) and [absolute differences](data/grid_differences.csv) provide the denominators. The largest cross-solver fundamental difference among all 173 registered spatial parts is 0.392684 dB, for `6c391de850370822bc0a`. The errors on the priority subset cannot be generalized to all parts.

### 2.3. Ordinary transitions and planar groups

An ordinary transition comprises a complete 15 mm radius double arc. The Cartesian runs use a 1 μm axial step, a nominal 24 μm pad and height-dependent transverse spacings. The nominal values are Cartesian results. The finer transported-frame tests provide a different representation of the same nominal geometry.

| Height (μm) | Cartesian transverse spacing (μm) | Fundamental (dB) | Three scalar modes (dB) | Frame fundamental (dB) | Released status |
|---|---:|---:|---:|---:|---|
| 50 | 0.2000 | 0.057172 | 0.040897 | 0.056759 | Candidate |
| 100 | 0.2000 | 0.041728 | 0.039331 | 0.040962 | Candidate |
| 150 | 0.1250 | 0.071858 | 0.057690 | 0.070827 | Candidate |
| 200 | 0.1750 | 0.139048 | 0.088849 | 0.137683 | Candidate |
| 250 | 0.1250 | 0.059337 | 0.054615 | 0.057787 | Candidate |
| 300 | 0.1750 | 0.127402 | 0.089305 | 0.125424 | Candidate |
| 350 | 0.0875 | 0.082082 | 0.068773 | 0.081118 | Candidate |
| 400 | 0.1750 | 0.082764 | 0.072011 | 0.081822 | Candidate |
| 450 | 0.0875 | 0.129832 | 0.092219 | 0.127280 | Unconverged |
| 700 | 0.1250 | 0.090501 | 0.078728 | 0.087574 | Candidate |

The [height table](data/vertical_R15.csv) is discrete. A 100 μm transition has lower modeled fundamental loss than a 50 μm one. The 450 μm case is sensitive to a boundary change in the moving frame. The M result is 0.125502 dB and a perfectly matched layer control gives 0.103882 dB, a difference of 0.021620 dB. The [height counts](data/height_counts.csv) show nine occurrences on O0 and nine on O2. Neither design uses the 700 μm entry.

The independent scalar code uses symmetric split steps along arc length. Its C, M, F and U transverse spacings are 0.50, 0.35, 0.25 and 0.175 μm, with corresponding axial steps of 1.50, 0.75, 0.50 and 0.375 μm. These labels are solver specific. The planar lookup takes the independent scalar F value where available. The 257 missing fine-grid entries use an upper stress price assembled from the M result, observed differences in the same family and independent spectral calculations. These cases are marked `scalar_M_guarded`.

| Planar family | Registered | With F | Guarded | Absolute F−M above 0.005 dB | Largest absolute F−M (dB) |
|---|---:|---:|---:|---:|---:|
| R15 single arc | 11,703 | 11,703 | 0 | 376 | 0.006113 |
| Other single radii | 1,460 | 1,203 | 257 | 10 | 0.005981 |
| Multiple arcs | 251 | 251 | 0 | 95 | 0.035667 |

The [family summary](data/planar_by_family.csv) reports one unresolved multiple-arc key for both receiver definitions. It affects two routes each on G6 and G7. Five [isolated R15 anchors](data/planar_R15_anchors.csv) compare the two solvers. A shared-prefix reading along an arc lacks an independent exit straight and serves only as a diagnostic.

**Exposure in the selected designs.** O0 contains 3,767 nonpropagation charges. The fundamental counts are 13 passing, 1,752 candidate, 13 unconverged and 1,989 proxy uses. O2 contains 3,762 charges, with seven passing, 1,760 candidate, eleven unconverged and 1,984 proxy uses. The [unconverged occurrences](data/unconverged_uses.csv) fall on nine O0 channels and seven O2 channels because one channel can contain several uses. A full numerical budget is possible despite incomplete convergence evidence.

## 3. Crossing-angle tests

### 3.1. Historical candidate v2

The historical P0 FullWAVE matrix compares the transmitted P2 port at 10 μm with a same-grid control. The [historical mesh table](data/v2_fullwave_mesh.csv) contains seven accepted spacings for four angles and two receiver definitions. The 0.30 and 0.32 μm runs failed the incident-field test and are excluded from the accepted series. The archived six-state quantity is explicitly a relative diagnostic. The following table uses the fundamental receiver.

| Angle | 0.25 μm | 0.18 μm | 0.15 μm | 0.12 μm | 0.10 μm | Absolute change from 0.12 to 0.10 μm |
|---|---:|---:|---:|---:|---:|---:|
| 45° | 0.135948 | 0.049022 | 0.040410 | 0.035044 | 0.032617 | 0.002428 |
| 60° | 0.103268 | 0.036043 | 0.029684 | 0.025704 | 0.023895 | 0.001809 |
| 75° | 0.089029 | 0.030453 | 0.025078 | 0.021679 | 0.020141 | 0.001537 |
| 90° | 0.082831 | 0.029428 | 0.023848 | 0.020480 | 0.019066 | 0.001414 |

Every numerical entry is in dB. At 45°, changing from the 0.18 μm spacing used in the historical fit to 0.10 μm changes the paired result by −0.016405 dB. The last two spacings are closer, yet the data do not establish a continuum limit. The four matched angular samples decrease with angle at each accepted grid. A feature inferred by mixing different solver configurations near 60° would lack this control.

### 3.2. Released v3 straight-crossing proxy

The nominal straight-crossing response comes from file-launched scalar BeamPROP. At each of 75 nodes, M uses 0.25 μm transverse and 0.35 μm longitudinal spacing, while F uses 0.20 and 0.25 μm. Both use a 24 μm half-window. Thirteen nodes also have U checks at 0.175 μm in both directions and a 24.5 μm half-window. At those sites the control set also includes a 30 μm half-window and a separate extension of the entrance and exit sections by 60 μm each. The nominal price is the F result. The [node values](data/crossing_nodes.csv) are distinct from interpolated event values.

| Angle group | Nodes | U checks | Held out | Largest absolute M−F (dB) | Largest holdout error (dB) | Holdout RMSE (dB) |
|---|---:|---:|---:|---:|---:|---:|
| 5° to 10° inclusive | 22 | 3 | 11 | 0.000921 | 0.003199 | 0.001125 |
| Above 10° to 20° inclusive | 17 | 3 | 8 | 0.000901 | 0.001260 | 0.000690 |
| Above 20° and below 40° | 15 | 1 | 8 | 0.000326 | 0.000659 | 0.000315 |
| 40° to 90° inclusive | 21 | 6 | 10 | 0.000229 | 0.000201 | 0.000089 |

The [interpolation check](data/crossing_grid.csv) withholds every second ordered interior F node and predicts it from its two retained neighbors. All 37 withheld nodes come from the same simulated curve. Their residuals measure interpolation within that curve. They do not measure the error of replacing a curved or closely spaced crossing by an isolated straight pair.

### 3.3. Separate local FullWAVE controls

The later compact FullWAVE study uses a globally specified incident field derived from the straight-guide fundamental pair. The table uses the TM-like launch, the paired fundamental projection and a P2 port at 10 μm. The usual runs use a symmetry half-domain. An additional full transverse y-domain check exists at 90° and 0.24 μm. The numerical values are relative losses in dB.

| Angle | FullWAVE 0.24 μm | 0.18 μm | 0.15 μm | 0.12 μm | BeamPROP F | 0.12 μm minus F |
|---|---:|---:|---:|---:|---:|---:|
| 40° | 0.077129 | 0.037900 | 0.031794 | 0.027768 | 0.024622 | +0.003146 |
| 60° | 0.050362 | 0.024163 | 0.020187 | 0.017499 | 0.013969 | +0.003530 |
| 90° | 0.038974 | 0.019113 | 0.015542 | 0.013299 | 0.010579 | +0.002721 |

The [transient replay](data/fullwave_time_checks.csv) squares overlap amplitudes and restores the sign of signed flux before time averaging. It compares the intervals from 65% to below 82% and from 82% through the final time. At 0.12 μm the largest of the three absolute changes between time windows is below $1.2\times10^{-7}$ dB. The spatial-grid dependence above remains visible. The [earlier](data/v2_fullwave_mesh.csv) and [later](data/crossing_fullwave_file.csv) FullWAVE studies use different launch and monitor conventions. Partial-domain projections do not support an absolute sum over all six vector states. None of these FullWAVE values replaces the v3 nominal F curve.

**Curvature and neighboring events.** In the archived G4 event 29, arm a, a curved example at 9.086389° gives 0.401199 dB compared with 0.335125 dB for its local tangent representation on the 0.25 μm test. In 181 selected neighboring-crossing pairs, the independent scalar residual at the finest available common grid relative to adding the isolated charges exceeds +0.005 dB in ten cases and is below −0.005 dB in thirteen cases. On channel 699 the residual changes from −0.063382 dB on G4 to +0.034907 dB on VR. The [diagnostics](data/components_checks.json) show that the direction of an interaction correction can depend on the layout.

## 4. Matched spatial turns and isolated full routes

The [eleven matched site pairs](data/matched_turns.csv) compare the installed spatial part on Z2177 with the corresponding conventional construction on Z2188. The comparison uses the finest primary grid available on both sides, U for eight sites and X for three. The mean fundamental excess charge falls from 0.174571 to 0.110131 dB per site. Eight sites improve. Channels 697, 873 and 897 worsen. Restricting the comparison to the eight pairs passing the grid screen on both sides leaves six improvements and two increases, with a mean change of −0.065170 dB per site.

Including local length changes, the sum of the eleven paired differences divided by 1,024 is −0.000697 dB. The independently assembled board difference is −0.000738 dB. The local controls and the board recipes partition the surrounding propagation differently. These paired tests support a specific local mechanism and cannot attribute the entire change from Z8204 to Z2177 to inclined turns.

### 4.1. Full-route checks against the additive budget

There are **eleven distinct board–channel combinations and fifteen grid cases**. Z1778 contributes eight distinct routes, Z2177 two, and Z2188 one. Four routes have two grids each. The fifteen cases comprise eight M, six F and one U calculation, with the same spacings as in Section 2.1. Each case produces two receiver records. Eleven cases are in the primary whole-route file. Four additional cases are marked “Later” below. The archive deliberately targeted sensitive routes and matched studies, so these observations do not constitute a random validation sample.

The full-route calculation preserves field history along one isolated channel. Both columns include identical nominal material propagation. The signed residual is **full-route BeamPROP minus additive v3**. Positive values mean the additive estimate is lower than the full-route result. Values are in dB. The [raw monitor replay](data/whole_and_late_native.csv) and [two-scope comparison](data/whole_route_checks.csv) retain the identifiers and unrounded values.

| Board | Channel | Grid | Source | Full route | Additive | Signed residual |
|---|---:|---|---|---:|---:|---:|
| Z1778 | 14 | M | Primary | 1.162077 | 1.125211 | +0.036865 |
| Z1778 | 16 | M | Primary | 1.060629 | 1.153844 | −0.093215 |
| Z1778 | 16 | F | Primary | 1.059039 | 1.153844 | −0.094805 |
| Z1778 | 102 | M | Primary | 1.033506 | 1.126221 | −0.092715 |
| Z1778 | 116 | M | Primary | 1.100089 | 1.081365 | +0.018724 |
| Z1778 | 116 | F | Later | 1.102692 | 1.081365 | +0.021327 |
| Z1778 | 118 | M | Later | 1.076885 | 1.023262 | +0.053623 |
| Z1778 | 118 | U | Later | 0.915575 | 1.023262 | −0.107687 |
| Z1778 | 178 | M | Primary | 0.727664 | 0.715552 | +0.012112 |
| Z1778 | 391 | M | Primary | 0.471384 | 0.468979 | +0.002405 |
| Z1778 | 610 | M | Primary | 1.433359 | 1.427206 | +0.006153 |
| Z1778 | 610 | F | Primary | 1.432691 | 1.427206 | +0.005484 |
| Z2177 | 637 | F | Primary | 1.033820 | 1.047589 | −0.013769 |
| Z2177 | 897 | F | Primary | 0.709423 | 0.689550 | +0.019873 |
| Z2188 | 697 | F | Later | 1.352941 | 1.315719 | +0.037222 |

On channel 16 the residual remains near −0.094 dB across an axial refinement. On channel 118 the full-route value changes by 0.161310 dB between M and U, reversing the sign of the discrepancy. That route was selected for its predicted sensitivity and remains unconverged. No full-route case in this table tests the newly selected O2 version of channel 610.

**What the stress limits cover.** The archived local intervals combine numerical controls, observed mesh differences and selected independent approximations. For the moving-frame entries the half-width floor is the largest of the metering change, applicable post-C refinement differences and 0.0005 dB. The range is then expanded to include applicable control and cross-solver values. The crossing charges also allow historical and local angular or geometry alternatives. Adding the lower or upper prices to the same propagation term gives a route-level stress interval. Eleven of the fifteen selected fundamental cases and fourteen three-mode cases fall outside these local sums. This is direct evidence that the intervals do not bound continuous field history. They are deterministic stress scenarios with no confidence level, coverage guarantee or manufacturing yield interpretation.

## 5. Process sensitivity and crosstalk

The [local process table](data/process_scope.csv) covers twenty board labels including O0 and Z1778, which have identical geometry. Each has ten one-factor changes. These vary square side length to 6.75 or 7.25 μm, index contrast to 0.006175 or 0.006825, wavelength to 1.29 or 1.33 μm with fixed material indices, layer pitch by ±2% or in-plane scale by ±0.1%. The archive evaluates changes on the same independent M grid and applies the paired changes to the nominal budget. Only 81 of 200 board–scenario combinations have all 1,024 channel pairs. O0 has all ten. O2 has both width tests and the lower-contrast test. Other O2 scenarios have 6 to 175 missing channels. A blank board result records incomplete coverage. The separate 22-profile comparison in the loss supplement uses a different set of field calculations and perturbations.

**A concrete clearance limitation.** For two adjacent-level straight guides crossing in projection, take a smooth vertical offset of opposite signs on the two arms,

$$
\delta z(s)=\pm a\sin^4(\pi s/B),\qquad 0\leq s\leq B,
$$

with zero offset elsewhere. The endpoints and tangents remain fixed. Taking $B=2$ mm and $a=0.25$ μm changes the central spacing from 50 to 49.5 μm. The disturbed straight section has minimum radius $B^2/(4\pi^2a)=405.285$ mm using consistent units. A curvature check alone would miss this reduction in clearance. The [geometry replay](verify_sensitivity.py) verifies the archived positions on the actual straight segments, the available support and the distinct channels in each matching. The [witness counts](data/offset_witnesses.csv) give 428 disjoint pairs on O0 and 424 on O2. They show possible simultaneous shortfalls for this constructed perturbation. They do not predict their rate in fabrication.

**Crosstalk.** Each board has $1024\times1023=1{,}047{,}552$ directed off-diagonal channel pairs. All 27 archived [coverage records](data/xt_scope.csv) report zero fully resolved direct native port-to-port pairs. Partial parallel-section estimates, local side-port readings and conditional stress calculations have narrower definitions. The full-board crosstalk level remains unknown. Eliminating same-plane crossings leaves projected intersections, and it provides no measured bound on coupling.

For an experimental claim about the O2 peak, the most informative next measurements would compare the two versions of channel 610 with identical launch and receiving conditions, then check channel 421 under the width perturbation that changes the predicted bottleneck. Independent checks of crossing neighborhoods, boundary-sensitive 450 μm biarcs and registration errors would address separate failure modes. No such measurements are claimed here.
