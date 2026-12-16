"""Supplement 1. Reproduce intermediate decisions and numerical limits."""
from compose import *
from itertools import count
import gzip
S=P/'04_Supplementary';G=S/'Geometry';O=S/'Optics/data';D=S/'Data'
def rows(path):
    with (gzip.open if path.name.endswith('gz') else open)(path,'rt',encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
ids=count()
def tx(t):return dict(id='X'+str(next(ids)),kind='text',en=t,zh=t)
def head(t):return dict(id='U'+str(next(ids)),kind='sub',en=t,zh=t)
def fo(i,t,alt):return dict(id='FS'+str(i),kind='fig',en=t,zh=t,extra=alt)
def eq(i,t):return dict(id='S'+str(i),kind='eq',en=t,zh=t)
def tb(i,t,header,data,w,a,n=''):
    assert len(w)==len(header)==len(a) and all(len(z)==len(w)for z in data)
    return dict(id='TS'+str(i),kind='table',en=t,zh=t,extra=dict(en=header,zh=header,rows=data,widths=w,align=a,notes=(n,'')))
def pg(i,label,*blocks):
    h=heading(d,'S'+str(i)+'.  '+label,False,1,False,i>1)
    fmt(h,pre=5 if i==1 else 0,post=5)
    emit_blocks(d,blocks)
d=base('Supplement 1 | '+ms.title[0],'Three-dimensional waveguide routing     ·     Supplement 1')
p=d.add_paragraph(style='01. Title');fmt(p,0,6,True,True)
put(p,"Supplement 1",size=16,bold=True)
p=zero(d.add_paragraph(style='09. Body First Paragraph'));fmt(p,0,6,True,True,ls=1.,align=Align.LEFT)
put(p,ms.title[0],font=UE,bold=True,size=10)
runs=rows(D/'construction_runs.csv')
rr=[[('Grouped'if i==0 else r['seed'])]+[str(r[k])for k in ('frozen_curves','direct','two','missing','lifts_on_routed')]+[f"{float(r['length_mm_on_routed'])/1000:.3f}"]for i,r in enumerate(runs)]
pg(1,'Construction inputs, repair and acceptance',
tx('Each port address gives connector, row and column. The lower row specifies 256 returns and 256 opposite-edge links. Quarter-turn copies of 128 upper-row pairs yield 112 returns and 400 adjacent-edge links. All 2,048 endpoints match the construction and the four optical designs.'),
head('Which information enters the empty volume?'),
tx('The program extracts identities from planar records and takes eight return groups and their levels from an assignment table. It sorts the other links by rotation group, four per group, and fills the quotas in Table S1 in order.'),
tb(1,'Prescribed order of allocation for the grouped construction',
['Family','Heights in allocation order (µm)','Paths per height'],
[['Lower returns','−325, −275, −225, −175','64, 64, 64, 64'],
['Upper returns','175, 225, 275, 325','16, 16, 40, 40'],
['Opposite edges','−125, −75, −25, 25, 75','52, 52, 52, 52, 48'],
['Adjacent edges','125, 375, 425, 475, 575, 625, 525','56, 56, 56, 56, 64, 64, 48']],[83,178,116],'lll',
'The first two rows are supplied. The other rows give capacities. See Data/initial_assignment.csv.'),
head('What changes after a failed assembly?'),
tx('The first horizontal pass used ordering seed 0 and a nominal budget of 600 per path. For the three failures the router tried lead lengths of 8, 16, 4, 2, 1 and 0.25 mm in that order, retaining the other approaches. All six new leads measured 8 mm. For example, the input landing of channel 219 moved from (2.697, 23.875) to (10.447, 23.875) mm at −75 µm. The next pass used seed 1 and a budget of 1,200. The recorded 269.9 s includes the construction and repair stages and excludes the independent replay. It is a single observation.'),
tb(2,'Height changes on the paths actually routed',
['Case','Frozen','Zero','Two','Open','Changes','Length (m)'],rr,[65,52,44,44,45,60,67],'lrrrrrr',
'Frozen counts complete return paths. Zero and Two count paths with those numbers of height changes. Open paths contribute no length or changes. The four numeric case labels are seeds.'),
tx('The four reassignments fix 368 curves and relax rotation grouping elsewhere. All score 2,273 conflicts between endpoint chords. Actual crossing and completion counts vary (Table 1).'),
tx('The 80 µm in-plane rule combines a 50 µm design width and a 30 µm gap. It is independent of the 7 µm optical core. For the variable-radius reference, a 62 µm screening distance to sampled transitions adds a search margin to the 50 µm acceptance rule.'),
tx('We could not verify inputs, logs and final boards for the five port-only runs, five controls or pilot. Their completion, timing and loss remain undetermined.'))
aa=[r for r in rows(G/'ablation_pairs.csv')if r['group']=='primary']
ap=[[str(i+1),r['seed']]+[f"{int(r[k]):,}"for k in ('off','on','off_d56_candidate_evals','on_d56_candidate_evals')]+[f"{float(r['decrease_pct']):.2f}"]for i,r in enumerate(aa)]
pg(2,'Constructing alternatives and testing the short S-bend',
head('Searching along an in-plane projection'),
tx('The projection determines the admissible endpoints of a height change. The search partitions straight runs into intervals and records which are occupied on each level. Arcs may stay at a level. An ordinary rise or fall can start only if a contiguous straight run can accommodate the entire footprint. Smooth spatial turns are tested in a separate replacement step.'),
tx(r'Let $D(u,a)$ be the least proposal cost at boundary $u$ and level index $a$. Initialize only the input level at the first boundary to zero. At each reachable state test the two updates below, where $m$ intervals cover the ramp to $b$ and $1\leq |a-b|\leq9$.'),
eq(1,r'D(u+1,a)\leftarrow\min\{D(u+1,a),D(u,a)+p_0\},'),
eq(2,r'D(u+m,b)\leftarrow\min\{D(u+m,b),D(u,a)+1+\lambda |b-a|+p_1\}.'),
tx(r'A fixed obstruction excludes the move. The penalties $p_0$ and $p_1$ vanish for clear intervals. In exploratory moves a finite penalty marks obstructing paths available for displacement. The coefficient $\lambda$ prices vertical travel in pitches. A length charge for the projection is deducted from the cost budget. Trace back from the required output level. On reinsertion failure, restore the saved paths. Only a fully rechecked board enters the candidate library.'),
head('Isolating planar arc combinations'),
tx('The matched arms permit or forbid local chains of directly joined arcs with opposite curvature. Channel 10 gives a short S-bend example. It uses the same span relation as Eq. (1) of the main text, with lateral displacement in place of height. Both arms start from the same legal 4,548-crossing layout and target 24,000 candidate evaluations. Finishing the last batch explains the overruns.'),
fo(1,'(a) Projected routes of channel 10 in paired run 1. Labels give full three-dimensional lengths. (b) Actual crossing counts. Both members of each pair share the input layout and seed.',
'Use of two opposing arcs avoids the large detour on channel 10. Three independent seed pairs reduce crossings.'),
tb(3,'Matched searches with planar arc combinations disabled and enabled',
['Run','Seed','Off','On','Tests off','Tests on','Fall (%)'],ap,[37,64,46,46,64,64,56],'crrrrrr',
'Off and On give same-level crossings. The means fall from 4,064.0 to 2,126.3, a reduction of 47.68%. The intervention covers a family of planar shapes. This comparison measures no optical benefit directly.'))
ctr=rows(G/'turn_controls.csv')
master=rows(D/'library_lineage.csv')
stages=['master/core','master/hybrid','master/newest','master/slim','result']
tabledata=[]
for title,stage in zip(['Core','Hybrid','Expanded','Parent','Final'],stages):
    group=[q for q in master if q['output']==stage]
    tabledata.append([title,str(len(group)),f"{int(group[0]['unique_routes']):,}",f"{min(int(a['input_lifts'])for a in group):,}",f"{int(group[0]['output_lifts']):,}"])
pg(3,'How the first 1,778-change layout arose',
head('Generating the complete paths'),
tx('Clearing the occupancy index does not remove geometric prior information. Two search branches inherited candidate projections and installed 215 or 208 direct guides before inserting the rest. In the latter, a 2,193-change source supplied projections. With 208 return curves reserved, insertion and rearrangement yielded a board with 1,877 changes. Its descendant with 1,842 changes was one of the four inputs to the core combination. Several other branches contributed routes to subsequent libraries (Table S4).'),
tb(4,'Selected combinations, each with its own input set',
['Combination','Input boards','Distinct paths','Best input','Output'],tabledata,[88,72,83,70,64],'lrrrr',
'The last two columns are height changes. Input sets overlap. Data/library_lineage.csv gives every input identifier, count and hash, including all 24 inputs to the final library.'),
head('One local geometric replacement'),
tx('For the parent in Table S4, 68 windows were screened, including 44 containing turns. Of 18,059 geometric alternatives tested, one replacement was feasible and accepted. The modified window on channel 741 begins at (147.5637, 16.3750, 0.525) mm and ends at (126.2683, 35.3876, 0.375) mm. Both positions and unit tangents are preserved. It contains a 61.65° tilted circular arc. The height decreases from 476.42 to 435.67 µm on that arc. The remaining drop occurs in the adjoining pieces.'),
tx('Direct comparison of the 1,024 path records gives one changed path. The resulting zero-crossing board is the first input to the final combination. At unchanged transition count, the final board uses 204 different paths and shortens the aggregate centerline from 126.07287 to 126.05664 m. The path of channel 741 is identical in those two boards.'),
head('A separate control starting from the early layout'),
tx('A different experiment started from the 8,204-change board. Run A rearranged projections and height schedules to reach 2,200 changes. At the same 2,687 windows, conventional connections yielded 2,188. Permitting inclined turns with a target of 2,177 met that target with three skew turns and eight ramps through turns. Dropping the target yielded 2,170. The comparison in Fig. S3(d) prices the eleven targeted replacements. This run and the libraries above have distinct starting conditions.'),
tb(5,'Independent control of the allowed turn geometry',
['Run','Seed','Sweeps','Before','Control','Target','Open'],[[r['run'],r['seed'],r['sweeps']]+[f"{int(r[k]):,}"for k in ('planar','control','target','open')]for r in ctr],[35,57,55,57,59,57,57],'lrrrrrr',
'Before is the rearranged board entering the replacement search. Control, Target and Open give achieved counts. B80 continues the B schedule for 80 sweeps. The target is a stopping rule.'))


pg(4,'Two lower bounds on the number of height changes',
head('All admissible zero-crossing paths between the specified ports'),
tx(r'On each interface, two pairs alternating around the boundary cannot both stay at that height. A simple arc separates the disk into two regions. In a half-open interval $[i,j)$ let $F(i,j)$ be the maximum number of pairs with both ends inside and no alternation. With $k$ the mate of $i$, either skip $i$ or include its pair and solve the intervals on its two sides.'),
eq(3,r'F(i,j)=\max\{F(i+1,j),\,1+F(i+1,k)+F(k+1,j)\}.'),
tx(r'Set empty intervals to zero. Omit the second term unless $i<k<j$. The maxima are 134 and 82 at 25 and 525 µm. Of guides 609–612 only 609 with 612 and 610 with 611 do not alternate. Both pairs face corner obstructions (Fig. S2).'),
fo(2,'(a) Chords encode terminal order. They are not proposed paths. (b) Analytic maximum-deflection arcs for the southwest corner. The drawing uses the same scale on both axes.',
'The remaining nonalternating pairs cannot turn away rapidly enough at a corner.'),
tx(r'Orient the two paths inward from $(a,0)$ and $(0,a)$, with $a=5.625$ mm, $R=15$ mm and $L=R/\sqrt{2}$. Until arc length $\pi R/4$ the first tangent deviates by at most $s/R$ from the positive vertical axis. Both paths exceed this length. Integration gives'),
eq(4,r'y(s)\geq R\sin(s/R),\qquad 0\leq x(s)\leq a+R[1-\cos(s/R)]<L.'),
tx(r'Since $a<R(\sqrt{2}-1)$, the first curve reaches $y=L$ before $x=L$. Exchanging axes yields graphs $x=f(y)$ and $y=g(x)$ on $[0,L]$ with values in $[0,L)$. The function $g(f(y))-y$ changes sign or vanishes at zero. Both curves must meet. Rotation covers the other pair. At most one of the four is direct. After excluding all four, Eq. (S3) gives 80. Hence $134+80+1=215$ is an upper bound on direct paths, requiring at least 1,618 changes.'),
head('All compatible selections from the 24 inputs'),
tx(r'For candidate $j$ of pair $i$ let $h_j$ count changes. Ignoring mutual conflicts gives 1,723. Assign a nonnegative price $p_C$ to each set $C$ of pairwise incompatible options. Any selection pays each price at most once. At scale $S=10^7$ a lower bound on the integer total is'),
eq(5,r'H\geq\left\lceil\frac{\sum_i\min_{j\in J_i}(S h_j+\sum_{C\ni j}p_C)-\sum_C p_C}{S}\right\rceil.'),
tx('Here $J_i$ is the set of options for link $i$. For 77 sets using 1,708 of 62,871 exclusions, the numerator is 18,570,000,000 minus 790,000,000. Thus at least 1,778 changes are required. The compact board attains this with 209, 675, 132 and 8 paths at 0, 2, 3 and 4 changes.'))

pg(5,'From simulated fields to per-path loss',
tx(r'The launch is the fundamental straight-guide mode. For receiver $q$ the detected power $P_q$ is the squared overlap with that mode or the sum over this and two odd guided modes. The latter is a secondary scalar receiver, with no extra polarization sum. We normalize each device to its corresponding straight monitor pair, with material attenuation off.'),
eq(6,r'D_q=-10\log_{10}\left[\frac{(P_{q,\mathrm{out}}/P_{q,\mathrm{in}})_{\mathrm{device}}}{(P_{q,\mathrm{out}}/P_{q,\mathrm{in}})_{\mathrm{straight}}}\right].'),
tx(r'FemSIM supplies the input mode. BeamPROP 2020.03 propagates through complete ordinary vertical pairs in Cartesian coordinates. For a spatial turn the calculation follows parallel-transported transverse axes. The scalar index correction is $-1.503(\kappa_x x+\kappa_y y)$ for signed inward curvature components. This first-order representation neglects the tensor terms of a full coordinate transformation. Each composite is projected once at its exit.'),
fo(3,'(a) Normalized longitudinal flux on the original 97 × 97 grid. The dashed contour shows the core. (b) Straight-guide through-arm response and three independent FullWAVE checks. (c) Mode-0 numerical ranges and the three-mode receiver. Symbols are offset horizontally for visibility. The 700 µm case is diagnostic only. (d) Spatial minus conventional excess loss for the matched controls in Section S3. Open markers flag at least one unconverged member.',
'The sampled transition response is nonmonotonic. Eight of eleven matched spatial replacements have lower excess loss.'),
tx('At each same-level event the model uses the angle between local straight tangents and the fine-grid through loss. Examples at 5°, 20° and 90° are 0.5360, 0.0800 and 0.0106 dB. Both arms are charged. For the reference layout, 1,266 geometric events give 2,532 arm contributions. This approximation omits field history and neighboring devices.'),
tx('We price contiguous planar arcs once. Scalar split-step grids use transverse and axial steps of (0.35, 0.75) and (0.25, 0.50) µm. Of 251 multi-arc groups, 95 shift by over 0.005 dB. Among 13,414 planar groups, 257 single arcs lack a fine result. We use their upper cost estimate on 41 peak-first paths and no compact paths.'))

gridrows=[['Frame M','0.250','1.000','24.0','173 + 11','(1,0)'],
['Frame F','0.250','0.500','24.0','46 + 11','(1,0)'],
['Frame U','0.200','0.500','26.0','42 + 11','(1,0)'],
['Frame X','0.175','0.375','24.5','9 + 3','(1,0)'],
['Crossing M','0.250','0.350','24.0','75','(2,2)'],
['Crossing F','0.200','0.250','24.0','75','(2,2)'],
['Crossing U','0.175','0.175','24.5','13','(2,2)']]
pg(6,'Numerical sensitivity and whole-path checks',
tb(6,'BeamPROP discretization and coverage',
['Calculation','Transverse','Axial','Half-width','Cases','Padé order'],gridrows,[80,67,52,58,56,64],'lrrrrc',
'Lengths in µm. Frame counts give spatial devices plus controls. Crossing counts are angles. The screening frame C uses 0.350 µm transverse spacing, 1.000 µm axial spacing and 24.5 µm half-width.'),
tx('Frame tests require C, M, F and U. A power excess above 0.0005 or a control or refinement change above 0.005 dB from M onward fails the screen. Of 184 cases, 38 passed, 131 lacked full tests and 15 failed. In the priority set, 49 of 49 meet the M–F limit, 41 the F–U limit and 22 the independent check.'),
fo(4,'(a) Ranked differences. FFT denotes the split-step check. (b) TM-like FullWAVE input. One mdB equals 0.001 dB. (c) Two receivers per isolated path. (d) Four compact paths on two grids each.',
'The sign of the propagation residual on channel 118 reverses between grid settings.'),
tx('At 40°, 60° and 90°, FullWAVE at 0.12 µm gives 0.00315, 0.00353 and 0.00272 dB more loss than BeamPROP. Refining from 0.15 to 0.12 µm shifts the 40° result by 0.00403 dB.'),
tx('Eleven of 15 BeamPROP mode-0 checks fall outside component ranges. Two grids give 1.07689 and 0.91558 dB on channel 118 against 1.02326 dB from the sum. Both checks of channel 610 use the compact path and give residuals near +0.006 dB.'),
tx('Figure 4(d) separately compares the additive model, four scalar propagation models, three emulator settings and seven perturbations at each of two forward-solver resolutions.'))


pa=rows(S/'Matched_v2/pairs.csv')
control=[[('Fixed' if r['layout']=='G4' else 'Variable'),r['seed'],r['events_A'],r['events_B'],f"{float(r['mean_A_db']):.5f}",f"{float(r['mean_B_db']):.5f}",f"{float(r['B_minus_A_mdB']):.2f}".replace('-','−')]for r in pa]
pg(7,'The optical decision and its scope',
head('One complete path per pair'),
tx(r'For each candidate $j$, let $x_j$ be binary and $c_j$ its fundamental loss rounded in units of $10^{-9}$ dB. Let $E$ be the set of cross-connection conflicts. Both selections obey the following constraints, with $h_j$ as in Section S4.'),
eq(7,r'\sum_{j\in J_i}x_j=1,\qquad x_j+x_k\leq1\ ((j,k)\in E),\qquad \sum_jh_jx_j\leq1778.'),
tx(r'We minimize $\max_j c_j x_j$ and then minimize $\sum_j c_j x_j$ at that minimum peak. The minimum on channel 610 bounds the peak from below at 1,394,420,792 units. The selection attains it. After excluding costlier options, the certificate adds 23 rounded integer inequalities and considers taking or omitting candidate 5082. The smaller branch bound equals the feasible total of 814,614,351,730 units. Geometry/replay_selection.py checks both bounds. The integer precision applies only to the optimization.'),
tb(7,'Route choice on channel 610 at the same board limit',
['Selection','Signed changes (µm)','Length (mm)','Vertical (dB)','Total (dB)'],
[['Compact','−300, +100, +200','211.024','0.30818','1.42721'],['Peak-first','−300, +250, −50, +100','208.975','0.28564','1.39442']],
[65,116,63,68,65],'llrrr',
'Ordinary vertical pair costs for 50, 200 and 250 µm are 0.05717, 0.13905 and 0.05934 dB. The sum at 50 and 250 µm is smaller than the 200 µm cost. The planar sums differ by less than 0.00001 dB.'),
tx('Of 452 paths replaced, 336 improved, 109 worsened and seven tied within numerical tolerance. The mean changed by −0.00859 dB and total length increased by 0.105 m. Across 22 common settings the mean differences ranged from −0.01013 to −0.00522 dB. Peak differences ranged from −0.05826 to +0.06326 dB. Both boards use nine 450 µm transitions. This span failed a numerical boundary test. Its common cost cancels in the mean difference but can affect individual paths.'),
tx('We vary core width (6.75 or 7.25 µm), core index (1.506175 or 1.506825), wavelength (1290 or 1330 nm) or path scale (0.999) separately. At 7.25 µm, channel 421 sets the peak for the peak-first design in both forward calculations. Its nominal component sum includes a turn that failed the grid test.'),
head('Separate crossing-tolerant control using the earlier response model'),
tx('A historical model (v2) used a planar envelope, a transition table and an angular response switching from BeamPROP interpolation to a FullWAVE fit at 40°. Paired searches kept a common start, seed, candidate pool and 768 proposals per arm. Arm A minimized crossings. Arm B used loss, including costs on the other guide at each affected crossing. Temperatures were calibrated separately.'),
tb(8,'Earlier matched searches under v2 only',
['Start','Seed','Events A','Events B','A (dB)','B (dB)','B − A (mdB)'],control,[60,37,52,52,54,54,68],'lrrrrrr',
'Mean losses come from v2 only. The fixed- and variable-radius starts use 62 and 79 alternatives, respectively. The six pairs represent saved replacements on the same 1,024 port pairs. They do not enter the v3 comparison.'))

orows=rows(D/'order_screen.csv')
ot=[[('Compact' if a['board']=='Z1778'else'Peak-first')]+[f"{int(a[k]):,}"for k in ('segments','eligible_intersections','directed_pairs','two_cycles','disjoint_triangles')]for a in orows]
pg(8,'Fixed-neighbor diagnostics and fabrication limits',
head('Which other heights would create a crossing?'),
tx('Take the longest stored horizontal straight per compact path, breaking ties by record order. Hold its projection and all neighbors fixed. Intersect it in plan with other horizontal straights. Exclude absolute sines at most 0.01 and points within 1 mm of either end of either straight. Each remaining site rules out the other straight’s height. Absence of a witness does not establish feasibility.'),
tx('The test excludes all 19 other heights for 537 paths. Repeating the count with end exclusions of 0, 2 and 5 mm gives 551, 522 and 469, respectively. On channel 741, the 117.068 mm run intersects channel 629 in projection 44.280 mm from its start and channel 558 at 44.893 mm. The neighbors lie at 425 and 325 µm, bracketing the 375 µm level. The diagnostic is independent of the 5° exception for crossing-tolerant layouts.'),
head('Minimum distance and order of inscription'),
tx(r'A 50 µm gap at a projected intersection has zero nominal reserve against closer placement. For example, on straight sections apply opposite offsets $\pm a\sin^4(\pi s/B)$ over a length $B=2$ mm centered on the intersection, with $a=0.25$ µm and $s$ measured from the window start. Both end poses are unchanged. The central gap becomes 49.5 µm. This is a geometric sensitivity test. It gives no process tolerance distribution.'),
tx('Suppose the beam enters from positive z, each guide must be written continuously and every projected crossing requires the deeper guide first. Prior modification can matter in laser writing [@Charles2012]. Under these particular conditions the two sites in Fig. S5 impose contradictory orders.'),
fo(5,'(a) Compact paths at two projected crossings, with the in-plane axes interchanged for clarity. (b) Channel 9 lies deeper at A and channel 341 lies deeper at B. Both sites also occur in the peak-first layout.',
'Two 50 micrometer vertical separations give opposite depth orders for a conditional one-sided process.'),
tb(9,'Conditional writing order from a subset of horizontal straights',
['Selection','Segments','Sites','Directed pairs','2-cycles','Triangles'],ot,[70,62,62,79,50,54],'lrrrrr',
'This separate screen uses angles of at least 5° and distances over 0.1 mm from all segment ends. A directed pair orders two guides. Triangles are vertex-disjoint witnesses found by a greedy search.'),
tx('In each of 27 archived masks, none of the 1,047,552 off-diagonal crosstalk values is fully resolved. Local through-arm loss gives no direct estimate of power reaching other ports.'),
tx('Numbers in brackets refer to the main bibliography. OpenAI Codex (GPT-6, OpenAI, 16 December 2026) generated internal text and assisted with verification and plotting code.'))
finish(d,S/'Supplement_1.docx')
