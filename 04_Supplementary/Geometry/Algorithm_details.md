# Geometric supplement S1. Routing methods and controlled comparisons

**Internal research draft — Not for submission**

A height assignment can separate routes whose endpoints force a planar intersection. The height changes themselves occupy finite space, so the assignment must be tested with actual curves. This supplement follows the saved layouts to distinguish the effects of topology, local curvature and three-dimensional rerouting. The [layout ledger](layouts.csv) binds each board to a geometry file, a validator or event report, and a SHA-256 digest. [Implementation sources](algorithm_sources.csv) identify the exact code and supporting records. Labels such as E3 and G4 are local experiment identifiers.

## S1.1 What was compared

| Question | Input and operation | Outcome and interpretation |
|---|---|---|
| Which connections should share a height? | Fixed port map, different symmetry and partitioning rules, then geometric routing | The complete C4, E1 and selected E3 boards had 12,338, 6,803 and 3,275 events. These are alternative constructions. |
| How much freedom does the path generator need? | Local height excursions and joint rerouting from E3, then a linked search | G4 ended at 1,283 events. Several freedoms changed. |
| What is the effect of tangent planar S bends? | Three seed-matched pairs from one converted G3 board, plus three time-limited pairs | The main paired means were 4,064.0 and 2,126.3 events. |
| Does radius choice help at fixed body interfaces? | Fixed-R15 and multiple-radius reoptimization from G4, with spatial repair | The selected repaired V2 board had 1,266 events. The matched fixed-radius run had 1,278. |
| What changes when loss guides search? | Separate geometric refinement from V2 | The archived engineering solution had 1,296 events, 1,976 transitions and a different crossing-angle distribution. |
| Can every platform be free of crossings? | Rebuild projections using G4 as input, then choose height schedules | The archived geometry Z8204 had zero same-height events and 8,204 transitions. |
| How much do simultaneous turns and height changes contribute? | Reroute Z8204, freeze a 2,200-transition layout, compare matching replacement windows | Relative to 2,188 in the control, the target solution saved 11 transitions and the unconstrained selection saved 18. |
| What can be certified? | Separate candidate generation and whole-route selection in a frozen library | The minimum is 1,778 in that library. The general geometric lower bound is 1,618. |

The endpoints are shared across these studies. Several trajectories branch from the same archived board. The row order does not define a single run.

## S1.2 Centerlines, events and physical restrictions

The plate spans $[0,150]^2$ mm in the plane and $[-0.350,0.650]$ mm in depth. Horizontal platforms occur at $z_j=-0.325+0.050j$ mm for $j=0,\ldots,19$. The two interfaces at $+0.025$ and $+0.525$ mm are included in these 20 levels. Height identifiers 1001 and 1002 refer to these two levels. The step is 50 µm and the outermost centerlines have a nominal 25 µm vertical margin. A 50 µm routing width plus a 30 µm gap defines the 80 µm same-height centerline rule. The 50 µm spatial distance rule applies to other inter-route pieces. Crossing-permitted stages exempt legal transverse same-height intersections from the planar separation requirement. The zero-crossing stages remove this exemption. The routing width is a geometric allowance and does not determine the optical core diameter.

A path consists of straight segments, circular arcs and height changes with matched position and unit tangent at each join. The nominal minimum radius is 15 mm. Curvature magnitude or sign may change at joins. A standard height offset $h>0$ uses two tangent arcs of radius $R$ with opposite curvature. Each subtends the angle $\phi$. Resolving their displacement and length gives

$$
h=2R(1-\cos\phi),\qquad
w=2R\sin\phi=\sqrt{h(4R-h)},\qquad
\ell=2R\phi .
$$

Here $w$ is the footprint along the local heading and $\ell$ is the true arclength. For $R=15$ mm, a one-level change needs approximately 1.7313 mm of straight projection. A single transition spans at most nine pitches or 450 µm. Even a one-level excursion with a return needs two footprints in addition to any intermediate horizontal segment. The same planar construction, rotated into the horizontal plane, produces a short tangent S bend for lateral displacement.

An **event** is an intersection of two different centerlines on a common physical platform. Multiple distinct intersections of a pair contribute separately. A route pair is counted once across the board, and a route incidence counts each participant. Projected intersections at different heights do not count. A zero-event result still needs a separate three-dimensional clearance test.

The independent recount in [curve_metrics.py](curve_metrics.py) uses exact line and circle equations in floating-point arithmetic, clips the roots to the finite segments and arc sweeps, and merges coincident primitive-endpoint hits within $10^{-4}$ mm per unordered pair and height. It computes the acute crossing angle from the two tangent vectors. Collinear overlap and invalid tangency are matters for the original geometry validator. The recount checks endpoints, port normals, horizontal and spatial arc lengths, joins, slope signs and platform heights. It takes the three-dimensional clearance verdict from the archived checks and their replays. The [event cross-check](event_crosscheck.csv) matches all route identities and heights in the G4, V2 and loss-aware event exports. The largest coordinate difference was below $3\times10^{-14}$ mm and the largest angular difference was below $7\times10^{-12}$ degrees. This is numerical agreement between two calculations on the same saved coordinates.

The original Z8204 clearance checker in *certify.py* first excludes spatially separated pieces using expanded projection boxes and monotone height intervals. For an arc of radius $R$ subtending $\theta$, its maximum deviation from the chord is the sagitta $s=R(1-\cos(|\theta|/2))$. For two candidate pieces let $g$ be a separating-axis gap for their chords. A conservative local distance bound in mm is $\max(0,g-s_1-s_2-10^{-9})$. A bound at least as large as the required spacing clears the pair. Ambiguous intervals are subdivided. At the stopping threshold, a point-to-point upper bound below the required spacing establishes a violation. Otherwise the test reports an unresolved pair. A pass requires both counts to vanish. This checker treats distinct routes. Port, boundary and self-interaction checks are separate. Numerical guard bands in a geometry test do not represent manufacturing tolerances.

## S1.3 Assigning limited heights

The fixed map consists of 368 same-side returns, 256 opposite-side connections and 400 adjacent-side connections. In the initial constructions eight levels were reserved for the return geometry. The other 656 connections were assigned to six direction families. The C4 reference moved entire rotational orbits together. E1 relaxed this coupling and distributed each family deterministically by port order across its assigned heights. E3 used the same family allocation and optimized membership.

For a family $F$, join two vertices in a conflict graph if the straight chords connecting their terminals cross strictly. The code evaluates four signed orientation tests, with absolute values smaller than $10^{-12}$ treated as zero. On these families the edge count can also be computed by alternating endpoints around the perimeter. For labels $a_i$ representing chosen heights, the score was

$$
J_F(a)=\sum_{\{i,j\}\in E_F}\mathbf{1}[a_i=a_j].
$$

A move of vertex $i$ from label $q$ to $r$ changes the score by $\Delta=n_i(r)-n_i(q)$, where $n_i(r)$ counts neighbors carrying label $r$. The implementation shuffled an initially balanced list of labels, performed greedy improving moves, then accepted non-increasing proposals or increasing proposals with probability $\exp(-\Delta/T)$. Cooling used $T_0=1.2$ and multiplier 0.99985 per trial. The default final partitioner allowed 10 restarts, 40,000 trials per restart and 60 s per family, ending early at zero or on timeout. Each restart competed using its terminal score. The single-height family had no assignment choice. Final loads could be unequal. The driver used earlier screening for the family allocation and evaluated complete geometry separately.

| Family | Nets | Heights in E1 and E3 | E1 score | E3 score, seed 11 |
|---|---:|---:|---:|---:|
| N–S | 128 | 2 | 1,568 | 392 |
| E–W | 128 | 3 | 1,008 | 134 |
| N–E | 100 | 2 | 750 | 246 |
| S–E | 100 | 2 | 750 | 246 |
| N–W | 100 | 1 | 1,009 | 1,009 |
| S–W | 100 | 2 | 750 | 246 |
| Total | 656 | 12 | 5,835 | 2,273 |

The [family table](topology.csv) gives per-height loads. The score omits entrance and exit geometry, bend footprints, cross-family interactions and the number of intersections that an actual pair may make. In a useful counterexample, E2 shared heights between opposite corners, achieved the much lower score 746 and routed only 1,021 nets with 9,372 events. All four E3 seeds achieved 2,273 in the score. Their realized results differed.

| E3 seed | Completed routes | Events on completed paths | Selection |
|---:|---:|---:|---|
| 11 | 1,024 | 3,275 | Passed and selected |
| 23 | 1,022 | 3,353 | Incomplete |
| 37 | 1,023 | 3,346 | Incomplete |
| 51 | 1,024 | 3,500 | Passed the separate replay |

The E5 handoff is byte-identical to E3 seed 11. There was no additional decrease attributable to repair at that handoff. Both E1 and E3 seed 51 passed the original validator on isolated copies in the [assignment replay](assignment_replay.json). The comparison of E1 with the best legal E3 seed combines a change of assignment method with seed selection. It estimates performance on this instance. It does not isolate a population-average annealing effect.

## S1.4 Making room for the curved paths

A local height excursion starts by locating crossing events along the arclength of a routed body. A candidate interval must fit an entry and a return on straight portions. The planner moves the intervening projection to another height, tests the two inserted ramps and the displaced body against surrounding curves, and recomputes the affected event counts. A failed trial restores the prior geometry. An interval can eliminate several events, but each excursion adds two transitions. From the 3,275-event layout the first accepted stage removed 172 events while adding 132 intermediate transitions on 60 routes. The next stage ended with 156 intermediate transitions on 68 routes.

The joint search ranked combinations of physical height, entrance and exit lead lengths, and planar corridors constructed from straight segments, circular turns and short S bends. Its more expensive checks used the full neighboring geometry. When several routes competed for the same region, the search could temporarily remove a neighborhood, place the most constrained routes first and then restore or replan the rest. The G4 implementation used a conflict graph and a spatial blocker index to propose height changes, moves of direct routes, component-based repairs and larger neighborhoods. It committed a complete legal replacement only when the recomputed crossing count decreased. Simulated annealing in the earlier discrete assignment stage and the monotone acceptance rule in this geometric search serve different purposes.

| Accepted geometry | Freedom or operation | Events | Pairs | Transitions |
|---|---|---:|---:|---:|
| E3, seed 11 | Selected assignment | 3,275 | 2,774 | 1,866 |
| ABC | Local excursions | 3,103 | 2,733 | 1,998 |
| DEF | Arc reconstruction and additional local sweeps | 3,061 | 2,705 | 2,022 |
| G1 | Return paths frozen, other routes jointly replanned | 1,485 | 1,414 | 1,956 |
| G2a | Reassign return paths as groups | 1,440 | 1,377 | 1,958 |
| G2b | Reassign individual return paths | 1,409 | 1,328 | 1,960 |
| G3 | Full geometric search including return paths | 1,395 | 1,325 | 1,952 |
| G4b | Dynamic regrouping | 1,371 | 1,306 | 1,954 |
| Linked G4c | Larger neighborhoods | 1,309 | 1,240 | 1,950 |
| Linked G4d | Continued neighborhood search | 1,283 | 1,221 | 1,950 |

A separate G3 run from the 3,061-event input ended at 1,646. Independent arms from the 1,395-event G3 checkpoint ended at 1,383, 1,393, 1,371, 1,338, 1,322 and 1,337 for C0, G4a, G4b, G4c-frozen, G4c-free and G4d. The 1,371-event G4b file is the first link of the progressive sequence. The independent G4c-free value 1,322 was a separate endpoint. Different starting points and accumulated budgets preclude attributing each sequential decrease to only one operator.

**Two log corrections matter.** The phase-C writer in *native3d/global_optimizer.py* hard-codes 2,606 in a summary field. The first history row, the stage-A count and the input geometry all establish 3,275 for this 20-height run. The 3,240-event B output was a separate trial. In phase D, screening 46 candidates led to no accepted joint repair. The first E run accepted a change on route 148 and reached 3,098. A second E run recorded no further acceptance and replaced the summary. The saved E log preserves both runs. Further F sweeps ended at 3,061. The evidence does not identify joint blocker removal as the source of this entire decrease.

## S1.5 Isolating the short planar S bend

The candidate switch in *layer2d.py* controls a local pair of tangent horizontal R15 arcs with opposite sweep signs and no intervening straight. The off arm still permits separate turns connected by a straight, two stored pieces of the same U-turn circle and all vertical S transitions. Turning this switch off does not ban every route containing several arcs. The generator filters both the requested primitive and the resulting geometry.

For a common starting state, the study re-expressed 213 affected routes in the G3 layout under the off rule. The conversion preserved the other routes and left zero local multi-arc regions. Its event count rose from 1,395 to 4,548. Both treatments then began from this same converted layout. Consequently the measured difference concerns the ability of the two searches to recover from that starting state. The conversion penalty is excluded from the paired effect.

| Seed | Off events | On events | Off minus on | Off evaluations | On evaluations | On regions |
|---:|---:|---:|---:|---:|---:|---:|
| 20261104 | 4,072 | 2,115 | 1,957 | 24,351 | 24,066 | 209 |
| 20261116 | 4,068 | 2,093 | 1,975 | 24,076 | 24,030 | 183 |
| 20261130 | 4,052 | 2,171 | 1,881 | 24,060 | 24,015 | 147 |

The protocol set a nominal budget of 24,000 planar candidate evaluations and a guard of 9,000 three-dimensional checks. Actual evaluation counts exceeded the target by 15–351. The on runs made 3,701–4,011 three-dimensional checks and the off runs made 2,849–2,967. The comparison therefore matches nominal search budgets, with differences in work performed. The unit of replication is a seed pair on this single port map.

The mean decrease was 1,937.7 events with sample standard deviation 49.9 across three pairs. The reduction calculated from the two means is $100(1-2126.3333/4064.0)=47.68\%$. Mean total length decreased from 164,915.745 to 157,178.098 mm. The auxiliary 900 s protocol recorded 955.59–988.31 s per run and means of 4,125.0 versus 2,643.3 events, a 35.92% decrease. These auxiliary runs use the same three seeds. The [paired observations](ablation_pairs.csv) and [summary](ablation_summary.csv) keep the protocols separate. Each result passed the archived validator. This is a descriptive comparison on one network. It cannot isolate the effect of all mixed changes that produced the earlier 1,283-event layout.

## S1.6 Allowing larger horizontal radii

The radius experiment froze the G4 endpoint and body interfaces, then reconsidered 1,110 movable planar bodies across 1,024 connections. A body is a horizontal subpath. Local alternatives used $R\in\{15,17.5,20,22.5,25,30,40,50\}$ mm for V2 and $R=15$ mm for V0. The default score in *02_engine/vbr/router.py* combines event count $C$, total angular deficit $A=\sum_e\max(0,45^\circ-\alpha_e)$ measured in degrees, planar length $L$ in mm, cumulative absolute turn $\Phi$ in radians, minimum radius $R$ in mm, bounding-box area $B$ in mm², and a blocking count $b$.

$$
J=10C+0.05A+0.02L+0.2\Phi+0.1(15/R)+0.0002B+0.05b.
$$

These are heuristic ranking coefficients. They do not express losses in dB. A larger radius can lower the curvature penalty while extending the occupied region. Refinement required a subsequent spatial repair because clearance among planar bodies alone does not test the nearby transitions.

| Seed | Fixed R15 before / after repair | Multiple radii before / after repair | Repaired event difference, V0 minus V2 |
|---:|---:|---:|---:|
| 0 | 1,276 / 1,280 | 1,267 / 1,273 | 7 |
| 1 | 1,274 / 1,278 | 1,265 / 1,266 | 12 |
| 2 | 1,274 / 1,278 | 1,265 / 1,266 | 12 |

The [radius controls](radius_controls.csv) record 38,892–38,900 evaluations for V0 and 30,395–30,736 for V2. These are seed-matched comparisons under different realized workloads. The 17-event decrease from G4 to V2 includes reoptimization that is also available to V0. Only the selected V2 seed-1 geometry was used for the independent full-curve recount of these six arms. The other five rows come from the archived search and repair summaries.

The selected run repaired 16 bodies. It produced 1,266 events on 1,214 route pairs, with 1,950 transitions and 155,054.228 mm of full length. Its planar length alone is 148,929.276 mm. The source comparison table retains pre-repair pair counts beside post-repair event counts. The repaired summary and the independent event recount agree on 1,214 pairs. The old validator required every planar arc to equal R15 and flagged 589 of the 1,800 arcs. The minimum-radius validation passed all 11 checks. The two rules must be identified when reporting a pass.

The loss-guided engineering solution used the repaired V2 board as its starting point. Its 1,296 events involved 1,251 pairs. It retained 92 direct routes, used 1,976 transitions and had length 155,391.320 mm. The geometry hash begins with 9e097a76 in the loss-aware delivery folder. Another matched decoding also has 1,296 events but only 1,950 transitions. An event count alone is insufficient to identify a loss result.

## S1.7 Constructing a board with no same-height events

The [endpoint argument](Transition_bound.md) proves that keeping the 92 direct V2 connections at their interfaces would force at least 143 crossing events and that at least 41 must change status to achieve zero. V2 provides that comparison. The saved zero-event search itself reads the fixed-R15 G4 geometry. This distinction follows from the input hash in *evidence/repeatability.json* and the path builder in *paths.py*.

The path builder retained 368 same-side U projections, used a single right-angle arc for each of 400 neighboring-side connections and generated straight or tangent two-bend paths for 256 opposite-side connections. A seeded offset staggered the positions of the opposite-side bends. The archived mode is *jitter5*. The solver partitioned projections into intervals no longer than 0.25 mm, marking potential geometric interactions using chord distances and sagitta allowances. Each occupied interval carried a 20-level mask. A vertical transition had to fit its full footprint on a straight segment.

For a fixed primary height $A$, a route could stay on its interface $I$ or follow the height pattern $I,A,(B,A)^*,I$, with an allowed intermediate $B$ chosen on each excursion. In the position-height dynamic program, staying on a level advances one interval. A transition advances by its footprint and charges the cost of every occupied level in that footprint. Clearance conflicts and their accumulated history guide successive rerouting. The search objective changes during refinement. Once a legal solution was found, the archived transition-loss lookup guided a first refinement. The next refinement added a per-transition ranking penalty of 0.005. This penalty is excluded from reported optical loss.

| Saved schedule | Same-height events | Transitions | Vertical travel (mm) | Total length (mm) |
|---|---:|---:|---:|---:|
| First zero, iteration 462 | 0 | 9,446 | 1,307.8 | 157,461.464 |
| First refinement | 0 | 8,230 | 1,189.4 | 157,457.286 |
| Final Z8204 | 0 | 8,204 | 1,188.6 | 157,457.289 |

The [schedule replay](schedule_replay.json) reconstructs all three saved solutions and checks continuous clearance using the archived checker. Each had zero violations and zero unresolved pairs. The final layout placed 951 routes through additional intermediate changes and used only endpoint changes on 73. It had no direct routes. A temporary log entry with 8,200 transitions was followed by a solution with a lower loss score with 8,204. The saved final board is the endpoint of a multicomponent search. No claim of minimum transition count follows from this history.

## S1.8 Separating rerouting from simultaneous turning and climbing

The *direct_8204* experiment accepted a saved Z8204 geometry file. It extracted port positions and headings, planar paths and initial lengths, then cleared the interior occupancy. An interval calculation identified 208 noninterleaving same-side returns that could be nested directly. Other connections received alternative tangent paths and straight-segment lengths. Dynamic programming over position and height, coupled with temporary removal of obstructing routes and rollback after failed replacements, produced a new complete arrangement. Run A first routed all connections at 2,817 transitions and reached the stopping threshold of 2,200 after 42 sweeps. The [fixed-extrema calculation](Transition_bound.md) explains why deleting shelves alone cannot yield this gain.

Once that arrangement was frozen, both arms examined the same 2,687 windows. Every replacement preserved the entry and exit positions and tangents. Controls could reposition ordinary S bends, change planar turns, eliminate redundant excursions and use long ramps on straight projections. The additional freedoms were a pair of mutually tangent tilted circular arcs and a sloped bridge through one or more turns. In the latter, vertical-plane arcs enter and exit a slope and inclined arc segments connect differently directed sloping lines. A continuous monotone change in height counts once, even if the horizontal heading rotates. The generator retained only improvements meeting its clearance and cost filters. Of the 2,687 windows, 19 yielded improvements only with simultaneous turning, 13 only in the control and 5 in both. The catalogue held 60 individual candidates.

An interval dynamic program selected nonoverlapping windows on each route for a given number of simultaneous turns. When candidates from different routes conflicted, the solver branched by excluding one of the conflicting choices and repeated the selection. The target mode minimized the number of simultaneous turns subject to at most 2,177 transitions. The open mode minimized transitions first. The resulting counts apply to this catalogue and its fixed input.

| Run | Seed | Sweeps completed | First complete | Rearranged | Control | Target | Simultaneous turns in target | Open |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 8854 | 42 | 2,817 | 2,200 | 2,188 | 2,177 | 11 | 2,170 |
| B | 1144 | 24 | 2,768 | 2,200 | 2,179 | 2,177 | 2 | 2,162 |
| C | 261 | 36 | 2,746 | 2,199 | 2,181 | 2,177 | 4 | 2,159 |
| B80 | 1144 | 80 | 2,768 | 2,041 | 2,035 | 2,035 | 0 | 2,015 |

The [controlled results](turn_controls.csv) show the importance of search duration. Runs A, B and C stopped when the rearranged board reached at most 2,200 transitions. B80 extended the search with the B seed and disabled that stop. It is a sensitivity test using the same seed. Its control already met the target. The nominal target is a design choice.

In A, the total decrease of 6,027 equals 6,004 from rearrangement, 12 from conventional replacements and 11 from permitting simultaneous changes. The last 11 correspond to 0.503% of the 2,188-transition control. Both control and target had 339.8 mm of cumulative vertical travel. The target retained every selected control option and added three tilted biarcs and eight bridges. The [fixed-catalogue frontier](turn_frontier.csv) gives 2,178 with ten simultaneous changes and 2,177 with eleven. Relaxing the target mode saved 18 relative to control. Allowing only the extra biarc family or only the extra bridge family yielded 2,183 or 2,171, respectively, by selection over the same catalogue. These effects overlap and must not be added.

[Route 637](A_turn_windows.csv) illustrates a local two-to-one change within a whole route that went from three transitions to two. The tilted pair turned through 63.5061° in horizontal projection while rising 450 µm over 16.692631 mm of curved path. The closest reported separation from route 75 lay between 50.0000 and 50.0001 µm. This is a numerically accepted design with essentially no demonstrated allowance above the nominal spatial threshold. It does not establish fabrication yield. On route 793 the bridge turned through 90° and only 120.642 µm of a 400 µm rise occurred in the turning portion. An optical calculation must distinguish the actual spatial pieces.

## S1.9 Whole-route selection and the optical handoff

A separate search in *experiments/optimize_1024* generated and recombined candidate boards. Its generators used nested returns, alternative projections, height schedules, coupled rerouting, targeted two-transition replacements, and local spatial turns and ramps. Some runs protected 215 direct routes and others protected 208. Whole-route selection can replace one route by a longer or more complex option if this enables a better compatible combination. The [certificate derivation](Transition_bound.md) gives the binary program, the integer lower bound and the scope of the optimum. It uses 24 input boards that already include a feasible 1,778-transition board. Run A at 2,177 is a separate comparison.

The certified layout and optical reference O0 are byte-identical. There are 1,761 standard transitions, 16 through-turn ramps and one skew turn in O0. The later spatial-loss study applies its own optical objectives within the recorded library. These geometry summaries keep the reference and optically selected solutions distinct.

| Board | Same-height events | Direct routes | Transitions | Vertical travel (mm) | Length (mm) |
|---|---:|---:|---:|---:|---:|
| O0 | 0 | 209 | 1,778 | 273.0 | 126,056.637 |
| O1 | 0 | 209 | 1,778 | 274.5 | 126,161.843 |
| O2 | 0 | 209 | 1,778 | 274.9 | 126,161.627 |
| O3 | 0 | 208 | 1,815 | 273.4 | 126,175.871 |

The equality of the transition counts in O0–O2 allows different geometries to be compared at the same count. The variation in length and vertical travel shows why a count alone cannot specify loss. All zero-event claims refer to the modeled centerlines. Optical coupling, insertion loss, manufacturing errors and device measurements require additional evidence.

