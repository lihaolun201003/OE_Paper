"""Concise supplementary document. All values are matched to the corresponding evidence folders."""
from compose import *
from itertools import count
S=P/'04_Supplementary'
G=S/'Geometry';O=S/'Optics/data';D=S/'Data'
ids=count()
def tx(t):return ms.p('X'+str(next(ids)),t,t)
def head(t):return ms.s('U'+str(next(ids)),t,t)
def fo(i,descr,alt):return ms.fig('S'+str(i),descr,'',alt)
def eq(i,texstr):return ms.eq('S'+str(i),texstr)
def tb(i,title,header,rows,w,a,n=''):return ms.tab('TS'+str(i),title,'',header,header,rows,w,a,(n,''))
def title(d):
    p=d.add_paragraph(style='01. Title');fmt(p,0,6,True,True)
    put(p,"Supplement 1",size=16,bold=True)
    p=zero(d.add_paragraph(style='09. Body First Paragraph'));fmt(p,0,6,True,True,ls=1.,align=Align.LEFT)
    put(p,ms.title[0],font=UE,bold=True,size=10)
def page(d,i,label,blocks):
    h=heading(d,'S'+str(i)+'.  '+label,False,1,False,i>1)
    fmt(h,pre=5 if i==1 else 0,post=5)
    emit_blocks(d,blocks)
def generate():
    d=base('Supplement 1 | '+ms.title[0],'Glass waveguide routing   /   Supplement 1')
    title(d)
    abl=[r for r in ms.tablefile(G/'ablation_pairs.csv') if r['group']=='primary']
    ap=[[r['seed']]+[f"{int(r[k]):,}" for k in ['off','on','off_minus_on','off_d56_candidate_evals','on_d56_candidate_evals']]+[f"{float(r['decrease_pct']):.2f}"] for r in abl]
    ctr=ms.tablefile(G/'turn_controls.csv')
    cp=[[r['run']]+[f"{int(r[k]):,}" for k in ['seed','sweeps','planar','control','target','savings_target','open']] for r in ctr]
    page(d,1,'What the paired controls isolate',[
        tx('All experiments use the same 1,024 port pairs. The reference numbers in brackets refer to the main article. V denotes the repaired variable-radius design. O0 denotes the geometric selection also archived as Z1778. A transition may span several height increments.'),
        head('Height allocation and geometric completion'),
        tx(r'For the six families in Section 2.2, a move from label $a$ to $b$ changes the graph score by $n_i(b)-n_i(a)$, where $n_i(b)$ counts neighbors with label $b$. The final partitioner permits ten restarts of 40,000 proposals and a 60 s limit per family. The score omits access geometry. With 7,172 family edges, seeds 11, 23, 37 and 51 all reached 2,273. They connected 1,024, 1,022, 1,023 and 1,024 pairs, respectively. The complete layouts had 3,275 and 3,500 events.'),
        head('Short tangent S bends and a separate radius control'),
        tx('The off arm forbids directly joined planar arcs of opposite curvature in the targeted bodies. Both arms start from a layout with 4,548 events (Table S1). A batch that crosses the evaluation limit is completed. Fractional reductions use the off count as denominator.'),
        tb(1,'Matched starting geometry and nominal evaluation budget',
           ['Seed','Off','On','Removed','Trials off','Trials on','Drop (%)'],ap,[65,43,43,54,58,58,55],'lrrrrrr'),
        tx('The ratio of means gives 47.68%. With a separate nominal 900 s budget (956–988 s elapsed) the paired means were 4,125.0 and 2,643.3, a 35.92% reduction. Under the radius control, fixed-radius continuation tested 38,892–38,900 candidates and variable radii tested 30,395–30,736. The extra 7–12 events saved after spatial repair include differences in search effort.'),
        head('Changing height through a turn'),
        tx('Each row of Table S2 starts from Z8204. After projection and height optimization we fix replacement windows and compare the conventional and expanded choices. The target is at most 2,177 transitions. The open column drops the target. B80 continues the B search for 80 sweeps without the early stopping threshold of 2,200.'),
        tb(2,'Transitions before and after replacement within the same windows',
           ['Run','Seed','Sweeps','Before','Control','Target','Saved','Open'],cp,[36,44,49,47,51,48,47,52],'lrrrrrrr',
           'Saved is control minus target. In A, three inclined arc pairs and eight ramps through turns account for the eleven targeted replacements. The other runs test dependence on the starting geometry.'),
        tx('On Z8204, merging consecutive like-signed changes gives 6,280 monotonic runs. Preserving every extremum would still require 6,416 transitions under the 450 µm cap. The reduction to 2,200 therefore required changes to the extrema.')
    ])
    page(d,2,'Lower bound for the fixed port geometry',[
        tx(r'At each interface, order the terminals counterclockwise from the southwest corner. The square is a topological disk. An arc joining two boundary points separates the two open boundary intervals between them. Thus two alternating pairs cannot both stay in the plane and remain disjoint. A direct route here is any route confined to its interface.'),
        tx(r'Let $F(i,j)$ be the largest nonalternating subset with both ends in the half-open interval $[i,j)$. Set $F(i,i)=0$. If $k$ is the mate of $i$, we may skip $i$ or include the pair and solve the two independent intervals on its sides. The second term is eligible only for $i<k<j$.'),
        eq(1,r'F(i,j)=\max\{F(i+1,j),\,1+F(i+1,k)+F(k+1,j)\}.'),
        tx(r'The two choices are exhaustive, so induction on interval length proves the recurrence. With fixed mates, time and storage are quadratic in the number of terminals. Among the 43 lower and 49 upper direct routes of V, 66 and 77 pairs alternate. The respective subset maxima are 25 and 26, so at least 41 of the 92 must change height. For all 512 pairs per interface the maxima are 134 and 82. Curvature tightens the second bound (Fig. S1).'),
        fo(1,'(a) Chords indicate endpoint order only. Four of the six pairs alternate. (b) Initial arcs of radius 15 mm illustrate the extreme lateral motion allowed by the curvature limit at the southwest corner.',
           'Two nearly parallel chord pairs cannot both remain at the upper interface. Perpendicular port normals 5.625 mm from the corner force a crossing within a 10.607 mm square.'),
        tx(r'Of routes 609–612, the nonalternating pairs are 609 with 612 and 610 with 611. In local corner axes, one port is at $(a,0)$ directed along $+y$ and the other at $(0,a)$ along $+x$, with $a=5.625$ mm. Set $R=15$ mm and $L=R/\sqrt{2}$. Up to arc length $\pi R/4$ the first tangent deviates by at most $s/R$ from $+y$. These routes are longer than this interval. Integration gives'),
        eq(2,r'y(s)\geq R\sin(s/R),\quad 0\leq x(s)\leq a+R[1-\cos(s/R)]<L.'),
        tx(r'The strict inequality follows from $a<R(\sqrt{2}-1)$. Thus $y$ increases to $L$ before $x$ can reach $L$. Exchanging axes gives continuous graphs $x=f(y)$ and $y=g(x)$ on $[0,L]$ with ranges in $[0,L)$. Since $g(f(y))-y$ is nonnegative at zero and negative at $L$, the two graphs intersect. The same argument applies to the other pair at a rotated corner.'),
        tx(r'At most one of these four routes can remain direct. Removing all four gives 80 from Eq. (S1). Hence at most $134+80+1=215$ routes remain direct. Each other route must depart and return, giving at least 1,618 transitions. An archived layout attains 215 direct routes with 1,894 transitions. Achieving both bounds simultaneously remains open.')
    ])
    page(d,3,'Certificate for the route library and the historical loss test',[
        head('A lower bound that uses only witnessed incompatibilities'),
        tx(r'We deduplicate 24,576 whole-route records within their assigned connections. Denote the resulting 9,427 candidates by $j\in J_i$ as in Eq. (4). Choosing each cheapest route independently gives 1,723 transitions. To account for conflicts, let $p_C$ be a nonnegative integer price for a set $C$ whose members are pairwise exclusive. For integer scale $S>0$,'),
        eq(3,r'H\geq\left\lceil\frac{\sum_i\min_{j\in J_i}(S h_j+\sum_{C\ni j}p_C)-\sum_C p_C}{S}\right\rceil.'),
        tx(r'For any feasible choice, each set incurs its price at most once. Subtracting every price from the priced total therefore gives a lower bound on the scaled cost. Taking independent minima can only decrease it. Division and rounding upward are valid because the transition count is integral. The reduced certificate uses 77 positive prices supported by 1,708 distinct exclusions between connections. At $S=10^7$ the priced minima sum to 18,570,000,000 and the deduction is 790,000,000. The quotient is 1,778.'),
        tx('The full archive contains 62,871 witnessed exclusions. Feasibility was checked on the assembled geometry. The first input already uses 1,778 transitions. O0 changes 204 paths and reduces length from 126,072.872 to 126,056.637 mm at the same count. The proof concerns transition count in this library.'),
        head('Why adding thirty intersections reduced the v2 budget'),
        tx(r'Let $E$ count physical intersections and $c$ denote the mean of the $2E$ arm losses. The crossing term per channel is $2Ec/1024$. Its decrease requires the new arm mean to fall by more than $1-1266/1296$, or 2.31%. The two arm means are 0.053196 and 0.043955 dB. The decrease at shallow angles accounts for most of the saving (Fig. S2).'),
        fo(2,'(a) Historical v2 arm charges at the observed angles. The solver changes at 40°. (b) Change in mean crossing loss by angle band. Text labels count physical events. One mdB equals 0.001 dB.',
           'The arm charge changes discontinuously at 40 degrees. Events in the two lowest bands fall by 11 and 22. The highest band gains 59 events but its summed loss falls.'),
        tx('At 20° or below, the contributions fall from 0.03318 to 0.01703 dB per channel. Linear bridges with half-widths of 0°, 2° and 5° at 40° were crossed with propagation rates of 0.03, 0.05 and 0.07 dB/cm. Zero width retains the original discontinuity. LA has the lower mean in all nine comparisons. Of 750 paths unchanged from V, 240 have different crossing neighbors or angles in LA. Each reroute must update losses on the affected neighbors. Eleven missing v3 arc groups affect thirteen LA channels.')
    ])

    gridrows=[['Frame M','0.250','1.000','24.0','173 + 11','(1,0)'],
              ['Frame F','0.250','0.500','24.0','46 + 11','(1,0)'],
              ['Frame U','0.200','0.500','26.0','42 + 11','(1,0)'],
              ['Frame X','0.175','0.375','24.5','9 + 3','(1,0)'],
              ['Crossing M','0.250','0.350','24.0','75','(2,2)'],
              ['Crossing F','0.200','0.250','24.0','75','(2,2)'],
              ['Crossing U','0.175','0.175','24.5','13','(2,2)']]
    page(d,4,'From simulated fields to a component price',[
        head('Launch, reference and two receivers'),
        tx(r'The nominal calculation uses a 7 × 7 µm² core and a 1.310 µm vacuum wavelength. For scalar modes normalized under the transverse overlap convention, let $P_q$ denote power in the chosen output subspace. The incoming field is fundamental. The receiver sets are $\{0\}$ for the fundamental and $\{0,1,2\}$ for the three-mode sum. For a device and its matched straight reference we calculate'),
        eq(4,r'D_q=-10\log_{10}\left[\frac{(P_{q,\mathrm{out}}/P_{q,\mathrm{in}})_{\mathrm{device}}}{(P_{q,\mathrm{out}}/P_{q,\mathrm{in}})_{\mathrm{straight}}}\right].'),
        tx('Each composite is projected after its last segment. BeamPROP 2020.03 propagates along the laboratory axis for ordinary offsets and in a transported frame for spatial turns. Table S3 gives the primary discretizations. An audit reproduced 808 monitor comparisons using 851 distinct monitor files, including 43 straight references. Agreement with recorded numbers checks their extraction.'),
        tb(3,'BeamPROP grid settings and coverage',
           ['Calculation','Transverse','Axial','Half-width','Cases','Padé order'],gridrows,[80,67,52,58,56,64],'lrrrrc',
           'Lengths are in µm. Frame counts are registered devices plus conventional controls. Crossing counts are angles. Frame C, used for screening, has 0.35 µm transverse and 1.0 µm axial steps with 24.5 µm half-width.'),
        head('Separating numerical checks from model assumptions'),
        tx('The moving-frame screen tests whether a charge is resolved above the monitor variation. A linear power excess above 0.0005, a same-grid control change above 0.005 dB or a refinement change above 0.005 dB from M onward fails the screen. A pass also requires C, M, F and U. The M to F comparison isolates the axial step. F to U changes both the transverse grid and the window.'),
        tx('For the 450 µm ordinary offset, replacing the frame boundary by a perfectly matched layer changes 0.12550 to 0.10388 dB at M. Both O0 and O2 use nine such offsets. Their nominal Cartesian charge is 0.12983 dB per offset. Equal counts cancel this particular shared price in a mean difference, although it still affects individual routes.'),
        tx('A separate split-step scalar solver supplies the planar terms. Its M and F grids use transverse and axial spacings of 0.35 and 0.75 µm, and 0.25 and 0.50 µm, respectively. Of 251 multiple-arc groups, 95 differ by more than 0.005 dB between these grids. The largest difference is 0.03567 dB. The 257 groups with no F result belong to the single-arc family with radii other than 15 mm.')
    ])
    page(d,5,'Numerical checks at three length scales',[
        tx('The 49 priority cases comprise 17 spatial devices in O0, 21 in Z2177 and 11 conventional controls. All 49 fundamental comparisons between M and F lie within 0.005 dB. This falls to 41 between F and U, and to 22 when the adopted value is compared with the independent scalar F result (Fig. S3(a)). Their largest discrepancies are 0.00086, 0.01906 and 0.03866 dB, respectively.'),
        fo(3,'(a) Each series is ranked independently. FFT denotes the independent split-step calculation. (b) Relative through loss from TM-like file launch on a symmetry half-domain. (c) Each pair corresponds to a complete single-path calculation and two receivers. (d) Height histories of channel 610 along their respective paths.',
           'Numerical discrepancies depend on the solver and on the type of refinement. Whole-path fundamental residuals have both signs. Channel 610 takes an additional height step in O2.'),
        tx('At the 75 straight crossing angles, the largest fundamental change from M to F is 0.00092 dB. Independent local FullWAVE results at 40°, 60° and 90° exceed the nominal BeamPROP values by 0.00315, 0.00353 and 0.00272 dB on a 0.12 µm grid. Changing from 0.15 to 0.12 µm still changes the 40° result by 0.00403 dB (Fig. S3(b)). The FullWAVE observable uses a paired fundamental projection. The v3 costs retain the BeamPROP curve.'),
        tx('For incidence on channel 108 at one 9.086° crossing, replacing tangent lines by local curved guides raises the loss by 0.06607 dB on the 0.25 µm transverse grid and 0.06508 dB at 0.175 µm. On the coarser grid, widening the window from 26 to 34 µm reduces the difference to 0.02858 dB. A single correction for all events at that angle would lack support.'),
        tx('The 15 full-path calculations cover 11 selected board–channel pairs (Fig. S3(c)). On O0 channel 118, two settings give 1.07689 and 0.91558 dB against 1.02326 dB from the component sum. These two cases set both extremes of the fundamental residuals. Their difference cannot be assigned to modal memory alone. The model comparison for channel 610 in Fig. S3(d) still needs paired propagation of both versions.')
    ])
    cert=ms.tablefile(O/'integer_certificates.csv')
    vals=[[r['tag'],f"{int(r['cap']):,}" if r['cap'] else 'Free',f"{int(r['admissible_columns']):,}",f"{int(r['selected_sum_ndb']):,}",f"{int(r['peak_ndb'])*1e-9:.6f}",r['guarded_routes']] for r in cert if r['tag'] in ('O1','O2','O3','E2')]
    stress=ms.tablefile(O/'v3_contrasts.csv')
    page(d,6,'What the optical optimization certifies',[
        head('A lexicographic objective and the route that sets the peak'),
        tx(r'Let $c_j$ be the rounded fundamental loss in units of $10^{-9}$ dB. Even without mutual conflicts, the worst selected loss cannot fall below the largest of the individual route minima. The eleven candidates for channel 610 set that bound. O2 meets it.'),
        eq(5,r'\max_i\min_{j\in J_i}c_j=1\,394\,420\,792.'),
        tx('O1 minimizes the sum at a cap of 1,778 transitions. O2 first excludes the twelve candidates above the attainable peak and then minimizes the sum at the same cap. E2 also excludes every route lacking a fine-grid planar value. O3 removes the cap and minimizes the sum. The certified sums in Table S4 equal the integer lower bounds.'),
        tb(4,'Finite-library certificates for nominal fundamental loss',
           ['Design','Cap','Options','Certified sum','Peak (dB)','Guarded'],vals,[46,45,58,101,65,62],'lrrrrr',
           'Options are counted before compatibility pruning. The sum is in units of 10⁻⁹ dB. Guarded counts selected paths containing at least one planar group priced at its upper value.'),
        tx(r'At an integer proof leaf, let $D_i$ denote the remaining options. Valid inequalities $Ax\leq b$ include the resource limit and mutual exclusions. For nonnegative integer multipliers $w$ and scale $S$, the following extends Eq. (S3) to the sum of rounded losses.'),
        eq(6,r'B=\left\lceil\frac{\sum_i\min_{j\in D_i}(S c_j+\sum_r w_r A_{rj})-\sum_r w_r b_r}{S}\right\rceil.'),
        tx('The weighted constraint residual is nonpositive at every feasible selection. Each branch splits the feasible set by inclusion or exclusion of a candidate. Propagating the smaller child bound back to the parent gives the global bound within the library. The O2 replay checks 23 rounded cuts and two priced leaves. Rounding changes a selected mean by at most half a unit.'),
        head('Shared component changes and scenario limits'),
        tx(r'For layouts A and B, let $d_j$ be the difference in use counts of component $j$ and $[l_j,u_j]$ its recorded range in dB. Let $\Delta P$ be the propagation difference per channel. Choosing a common price for all uses of the same component gives'),
        eq(7,r'\Delta_{\min}=\Delta P+\frac{1}{1024}\sum_j\min(d_jl_j,d_ju_j).'),
        tx('Replacing the minimum by the maximum gives the upper extreme. The resulting intervals are −0.01562 to −0.00206 dB for O2 minus O0, and −0.000053 to +0.000166 dB for O2 minus O1. Only twelve routes differ between O1 and O2. The recorded price ranges leave their mean ordering unresolved. No probability distribution is assumed.')
    ])
    order=ms.tablefile(D/'order_screen.csv')
    cov=[['O0' if r['board']=='Z1778' else r['board']]+[f"{int(r[k]):,}" for k in ['segments','eligible_intersections','directed_pairs','two_cycles','disjoint_triangles']] for r in order]
    page(d,7,'Crosstalk, placement and writing order',[
        tx('The 27 archived crosstalk records each contain 1,047,552 directed off-diagonal pairs. None has a fully resolved native port-to-port value under the recorded validation mask. Local through-port losses provide no measure of the undetected power delivered to any specific output.'),
        head('Placement margin at projected intersections'),
        tx(r'At an intersection of straight segments on adjacent heights, apply opposing vertical offsets centered on the same projected point. With $B=2$ mm and $a=0.25$ µm use'),
        eq(8,r'\delta z(s)=\pm a\sin^4(\pi s/B),\quad 0\leq s\leq B.'),
        tx(r'The offset vanishes elsewhere and preserves the end poses. The local minimum radius is $B^2/(4\pi^2 a)=405.28$ mm. The central gap falls from 50 to 49.5 µm. The archive contains 428 disjoint pairs in O0 and 424 in O2 with enough straight length for this construction. These examples test the margin geometrically. Their frequency in a manufacturing process is unknown.'),
        head('A conditional test of whole-path inscription'),
        tx(r'Prior modification of the glass can affect later writing [@Charles2012]. Consider three additional assumptions. The beam enters from $+z$, each route must be completed without interruption and at every projected intersection the deeper guide must be written first. In O0, channels 9 and 341 impose both orders (Fig. S4). The same two sites occur in O2.'),
        fo(4,'(a) Projected segments of channels 9 and 341 in O0. The horizontal axis is y. Both sites have $x=144.375$ mm, at $y=77.875$ and 142.125 mm. (b) The lower z value is deeper for the stated access direction.',
           'At site A channel 9 is below channel 341. At site B it is above channel 341. The required ordering therefore reverses.'),
        tb(5,'Post hoc precedence test on a subset of projected straight sections',
           ['Layout','Segments','Intersections','Directed pairs','Two-cycles','Disjoint triples'],cov,[42,54,68,71,64,78],'lrrrrr'),
        tx('The screen retains horizontal straight segments. Intersections must be at least 5° in angle and more than 0.1 mm from all segment ends. Directing each pair from deep to shallow gives a precedence graph. The two-cycles all involve channel 9. A greedy search also found the vertex-disjoint directed triangles in Table S5. Each triangle needs at least one changed route or an exception to the writing rules. These counts are lower bounds for the stated rules. Whether the process imposes them requires an experimental test.')
    ])
    page(d,8,'When the predicted ranking changes',[
        head('Two sensitivity tests for the registered layouts'),
        tx('The shared component ranges in Eq. (S7) preserve the sign of both main contrasts. Z8204 minus V spans +0.16145 to +0.33704 dB. O0 minus V spans −0.34994 to −0.18517 dB. For R4 minus O0 the same calculation gives −0.00780 to +0.00235 dB (Fig. S5).'),
        tx('The 32 discrete settings answer a different question. Of 9,427 candidates, 8,395 have every required value. Excluding guarded prices leaves 8,364. Enforcing the ten local peak limits leaves 8,332, and the other 22 limits leave 8,318. With R4 the smallest mean saving occurs under reduced index contrast. All peaks match O0. These deterministic settings sample only specified perturbations.'),
        fo(5,'(a),(b) Fundamental mean differences at 0.05 dB/cm. Symbols mark nominal values, bars span shared component changes and the diamond flags a range containing zero. (c),(d) Separate post hoc test. The 1,011 pairs retain their actual neighbors. The cumulative angle term in (d) uses the 75-node curve. Historical v2 values are reported separately in Table 1.',
           'The nominal means of the two principal crossing-free designs remain on opposite sides of V in the price stress test. A separate paired diagnostic shows a decrease for channel 426 despite more events.'),
        head('Post hoc comparison on the intersection of the two data sets'),
        tx('We rebuilt the V and LA arc groups from geometry and retained all incident events, including those with neighbors outside the subset. We used only the common v3 fundamental lookup values, interpolating the 75 straight crossing nodes at each event angle. All four terms on V agree with the registered values to within 10⁻¹² dB per channel. Thirteen LA channels lack a planar group.'),
        tx('Among the remaining 1,011 pairs, the nominal mean changes from 1.03975 to 1.02707 dB. The mean difference of −0.01267 dB spans −0.03229 to +0.00860 dB when shared device and angle-node prices vary within their recorded ranges. Channel 426 illustrates the effect of replacing shallow intersections. The subset is selected by catalog coverage and cannot establish the ordering of the complete layouts.'),
    ])
    pairs=ms.tablefile(S/'Matched_v2/pairs.csv')
    pairtable=[[r['layout'],r['seed']]+[f"{int(r[k]):,}" for k in ('events_A','events_B')]+[f"{float(r[k]):.6f}" for k in ('mean_A_db','mean_B_db')]+[f"{float(r['B_minus_A_mdB']):.3f}".replace('-','−')] for r in pairs]
    page(d,9,'Crossing count and loss at a matched search budget',[
        head('Changing the objective before sequential rerouting'),
        tx('The comparison of V and LA includes extra search. To isolate the choice of objective more closely, we reanalyzed a preceding experiment. In each pair both arms started from the same layout and used the same set of candidate replacements, a 5° minimum angle and 768 proposals. Arm A minimized physical crossing count. Arm B minimized the v2 fundamental loss sum. Both annealers used the same seed, with temperatures calibrated to the respective objectives. The accepted moves and subsequent trajectories can differ.'),
        tx('The fixed-radius layout G4 and the variable-radius layout V offered 62 and 79 binary replacements, respectively. The G4 screen removed one conflicting option before the searches. Two further archived starts were excluded because all twelve outcomes from those starts used four 700 µm transitions, exceeding the present 450 µm limit. All retained layouts connect the same 1,024 port pairs.'),
        tb(6,'Matched historical searches before the engineering refinement',
            ['Start','Seed','Count A','Count B','Mean A (dB)','Mean B (dB)','B − A (mdB)'],pairtable,[36,34,49,49,70,70,69],'lrrrrrr',
            'All six pairs use the same 1,024 connections. The last column gives the difference of the unrounded means.'),
        head('Could a different choice among count ties match arm B?'),
        tx(r'For each binary move $j$, let $n_j$ be its signed change in event count and $b_j$ the change in summed dB loss across all affected routes. In the stored additive model, dropping compatibility restrictions gives a count bound by adding all negative count changes to the starting count. Arm A attains this bound in every run. Thus all count minimizers must take every negative change and no positive change. Even granting the best loss change for each zero-count tie independently, the mean is bounded below by'),
        eq(9,r'\bar L_{\mathrm{count}}\geq\bar L_{\mathrm{start}}+\frac{1}{1024}\left(\sum_{j:n_j<0}b_j+\sum_{j:n_j=0}\min(0,b_j)\right).'),
        tx('G4 and V have 17 and 45 zero-count moves. Their respective lower bounds are 1.046474 and 1.037308 dB. The smallest gap from this bound to a B result is 5.306 mdB for G4 and 1.505 mdB for V. Tie breaking alone cannot recover this saving within these two candidate sets. This bound does not apply after generating new paths or changing the optical model.'),
        head('Checks on the six pairs'),
        tx('Repricing 12,288 routes from geometry agrees with the incremental budget to within 10⁻¹² dB per channel. One G4 intersection of guides 723 and 743 uses an archived directional response on the 723 arm. Replacing it by the uniform angular curve raises each G4 count solution by 0.000434 dB in the mean and leaves the loss solutions unchanged. The sign also persists in all nine propagation and angular-bridge settings per pair. These are model checks on saved layouts. No measurement resolution is implied.')
    ])
    sr=[x for x in ms.tablefile(D/'reversal_summary.csv') if x['links']=='all']
    sr=[[name]+[x[j] for j in ('nominal','above_50_mdB_each','all_registered_prices','all_prices_and_alpha_004_to_006')] for name,x in zip(['Mode 0','Three modes','Both tests'],sr)]
    page(d,10,'Does the loss reversal occur on individual connections?',[
        tx('A change in two board averages could come from different sets of channels. We therefore compared the three versions of each port pair (Fig. S6). For 698 connections the fundamental loss in Z8204 exceeds that in V while the loss in O0 is lower. On seven connections the two inequalities are reversed. Differences within one billionth of a decibel count as ties.'),
        fo(6,'(a) Paired fundamental loss differences. The lower right quadrant has the ordering O0 < V < Z8204. The diamonds mark channels 426 and 741. (b) Number of channels for which both differences in the indicated directions exceed the horizontal threshold. The dotted curve uses the least favorable component values for each comparison.','Two loss differences for the same port pair and channel counts versus the required loss margin.'),
        tx('On channel 741, shown in Fig. 5, Z8204 adds 0.7063 dB and O0 saves 0.3670 dB relative to V. On channel 426 the six intersections in V cost 1.1379 dB under v3. Even the eight transitions in Z8204 leave that route 0.7448 dB below V. Of 377 routes without same-height crossings in V, 220 show the same ordering as channel 741. Changes in their own lengths, bends and transitions suffice to reverse the sign.'),
        head('Sensitivity of the paired comparison'),
        tx(r'Let $x_i$ and $y_i$ be the horizontal and vertical coordinates in Fig. S6(a). Applying the shared prices in Eq. (S7) to one connection at a time gives the nominal margin and its lower bound, where the superscripts denote the two ends of each difference interval.'),
        eq(10,r'm_i=\mathrm{min}(x_i,-y_i),\qquad m_i^{\mathrm{low}}=\mathrm{min}\left(x_i^{\mathrm{low}},-y_i^{\mathrm{high}}\right).'),
        tb(7,'Connections satisfying both inequalities among the same 1,024 pairs',
           ['Receiver','Nominal','Above 0.05 dB','All prices','Prices and attenuation'],sr,[78,55,75,55,114],'lrrrr',
           'The last two columns vary all component prices in their recorded ranges, first at 0.05 dB/cm and then over 0.04–0.06 dB/cm. The third row counts connections meeting the condition for both receivers.'),
        tx('A positive lower margin preserves both signs for every allowed price vector. Different channels can reach their extremes at different vectors. The resulting count is a lower bound on the number retaining both signs. These deterministic tests do not bound errors due to coherent propagation, fabrication or unmodeled coupling.')
    ])
    finish(d,S/'Supplement_1.docx')
if __name__=='__main__':generate()

