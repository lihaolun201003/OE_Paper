# Geometric supplement S2. What can be proved about the number of height changes?

**Internal research draft — Not for submission**

Three questions arise from the same 1,024 connections. How many crossings are unavoidable if a selected set of routes stays at the interfaces? How many height changes must any crossing-free board use? Can the archived library of entire routes achieve fewer than 1,778? Each question has a different feasible set. [The portable verifier](check_bounds.py) reproduces the numerical arguments below using the tables in this directory. [The full audit](audit_geometry.py) connects them to the original geometries.

| Restrictions | Quantity being bounded | Result |
|---|---|---|
| Preserve the direct status of all 92 direct V2 routes | Same-height crossing events | At least 143 |
| Seek zero same-height crossings while retaining as many of these 92 as possible | Members of the 92 that must leave their interface | At least 41 |
| Preserve every successive height extremum of the 8,204-transition board | Transitions, each spanning at most 450 µm | At least 6,416 |
| Fixed terminals and port normals, minimum bend radius 15 mm, continuous paths in the plate, zero same-height crossings | Number of transitions | At least 1,618 |
| Additionally restrict each connection to its recorded alternatives from 24 boards | Number of transitions | Exactly 1,778 at optimum |

## S2.1 Definitions and hypotheses

Each connection joins two distinct boundary ports at the same height. The square has side $D=150{,}000$ µm. Each interface, $z=25$ or $525$ µm, has 512 connections and 1,024 distinct port positions. A **direct route** in this supplement remains at its interface throughout. It can contain bends. Every other route must leave the interface and return. A **transition** is one continuous monotone height change, including entry to or return from the interior. Traversing a nonzero horizontal shelf before continuing the climb starts a new transition. Several tangent sloping pieces may form one transition.

We assume the archived centerline rules, including fixed port poses, inward tangent at each port when followed into the plate, continuity of position and tangent, and radius of curvature at least 15 mm. At zero crossings, curves on a common horizontal plane must be disjoint. Same-plane overlaps and tangencies are inadmissible even in the crossing-permitted runs. The combinatorial calculations use integer micrometres. The radius argument also applies to piecewise smooth planar curves with bounded curvature and continuous tangent.

## S2.2 Alternating terminals and the interval calculation

Measure perimeter distance counterclockwise from the southwest corner, along S, E, N and W. The coordinate is $x$, $D+y$, $3D-x$ or $4D-y$, respectively. Represent connection $i$ by the ordered positions $u_i<v_i$. Two pairs alternate exactly when one endpoint of the second pair lies strictly between $u_i$ and $v_i$ and its mate lies outside. With alternating endpoints, two planar arcs in a disk must meet. Indeed, the first arc separates the two boundary intervals containing the endpoints of the second. This is the crosscut consequence of the Jordan curve theorem. Extra turns cannot remove this obstruction. Under the legal-contact rules at least one intersection per alternating pair must be counted.

Sort all selected endpoints at one height, relabel them $0,\ldots,m-1$, and let $k$ be the mate of endpoint $i$. Define $F(i,j)$ as the maximum number of nonalternating pairs lying wholly in the half-open interval $[i,j)$. Use $F(i,i)=0$. Omitting $i$ gives $F(i+1,j)$. If $i<k<j$, including the pair forces every remaining accepted pair to lie wholly on one side of that pair. Hence

$$
F(i,j)=\max\left\{F(i+1,j),\ 1+F(i+1,k)+F(k+1,j)\right\}.
$$

Omit the second term when the mate is outside the interval or lies to the left. These two disjoint choices exhaust all feasible subsets, which proves the recurrence by induction on interval length. It takes $O(m^2)$ time and storage for a fixed pairing. To count maximizers, multiply the counts in the two subintervals when taking a pair, add counts on a tie, and count the empty set once. A maximum set from this recurrence satisfies endpoint ordering. Additional physical tests may exclude it.

### The 92 direct routes of V2

The [endpoint table](endpoint_map.csv) marks direct routes identified from the repaired V2 seed-1 geometry. [The event table](direct_pairs_V2.csv) records every pair of direct routes that actually intersects, its event multiplicity, and whether alternation forces an event.

| Interface (µm) | Direct V2 routes | Observed pairs | Observed events | Forced pairs | Maximum nonalternating subset | Minimum changing status |
|---:|---:|---:|---:|---:|---:|---:|
| 25 | 43 | 71 | 76 | 66 | 25 | 18 |
| 525 | 49 | 83 | 89 | 77 | 26 | 23 |
| Total | 92 | 154 | 165 | 143 | 51 | 41 |

Thus even if every planar shape is free to change, keeping all 92 direct forces at least $66+77=143$ pairwise events. A zero-crossing design must move at least $(43-25)+(49-26)=41$ of these routes away from their interface somewhere along the path. This is a necessary condition. It gives no construction with exactly 41 changes. The 165 observed events form a subset of the 1,266 events on the complete V2 board. The [retention audit](direct_retention.csv) shows that the 8,204-transition design released all 92. The 1,778-transition design retained one of the 92 as direct and made 208 other routes direct.

## S2.3 A conditional bound if the height extrema are retained

For each archived path in Z8204, remove level stretches and combine successive height changes with the same sign. This operation leaves 6,280 monotone runs of magnitudes $h_j$ across the 1,024 routes and preserves the 1,188.6 mm cumulative vertical travel. Preserving the successive extrema requires at least

$$
\sum_j\left\lceil h_j/(450\ \mu\mathrm{m})\right\rceil=6{,}416
$$

transitions. The [run histogram](Z8204_extrema.csv) shows 136 runs longer in height than 450 µm, each requiring one additional transition. The calculation ignores where the transitions could fit. A redesign allowed to remove extrema, choose different heights or change planar paths can pass below this bound. This explains why the large change from 8,204 to 2,177 depends on rerouting.

## S2.4 General lower bound at the fixed port map

Applying the interval recurrence to *all* endpoints gives 134 at $z=25$ µm and 82 at $z=525$ µm. Any non-direct route must undergo at least two transitions because its endpoints have equal height. Endpoint alternation alone therefore gives $2(1024-134-82)=1616$.

### A corner exclusion adds two transitions to the bound

The following four routes all lie at the upper interface when direct. Perimeter coordinates are in micrometres, with origin and orientation as above.

| Route | First coordinate | Second coordinate |
|---:|---:|---:|
| 609 | 155625 | 444375 |
| 610 | 5625 | 294375 |
| 611 | 305625 | 594375 |
| 612 | 144375 | 455625 |

Four of the six pairs alternate. The two exceptions are (609, 612) at the southeast and northwest corners and (610, 611) at the southwest and northeast corners. At each listed corner, the ports are on perpendicular edges, each 5.625 mm from their common corner. The finite bend radius forces these pairs to meet if both routes stay planar.

To see this, orient local axes from a corner into the square. Follow the first route from $(a,0)$ with tangent along $+y$, and the second from $(0,b)$ with tangent along $+x$. Put $R=15$ mm and $L=R/\sqrt{2}$. For the first route, the absolute deviation of the tangent from $+y$ at arclength $s$ is bounded by $s/R$. For $0\le s\le\pi R/4$, it follows that

$$
y'(s)\ge\cos(s/R)>0,\qquad |x'(s)|\le\sin(s/R).
$$

All routes are long enough to use this interval because the shortest port-to-port chord is 34.25 mm. At $s=\pi R/4$ the first route has reached $y\ge L$. Until it reaches $L$, its horizontal coordinate obeys

$$
0\le x(s)\le a+R(1-1/\sqrt{2})< L
$$

whenever $a<R(\sqrt{2}-1)$. The same holds for $b$ on the other edge. Here $a=b=5.625$ mm and the threshold is approximately 6.2132 mm. The code checks $(a+R)^2<2R^2$ in integer micrometres to avoid rounding the threshold.

Consequently the two initial arcs can be expressed as continuous graphs $x=f(y)$ and $y=g(x)$ on $[0,L]$, with values in $[0,L)$. The function $g(f(y))-y$ is nonnegative at zero and negative at $L$. It vanishes somewhere in the interval, proving intersection. Reflection or rotation gives the same conclusion at the other corners. One such corner suffices for each exceptional pair.

The four connections are therefore pairwise incompatible as direct routes on the upper interface. Removing all four and rerunning the recurrence gives 80. Adding back at most one yields at most 81 on that interface. Hence

$$
N_{\rm direct}\le134+81=215,\qquad
T\ge2(1024-215)=\mathbf{1618}.
$$

The relaxed maximum has 32 endpoint choices at the lower interface and one completion for each of the four allowed upper-interface choices, giving 128 combinations. The archived full layout s1 achieves 215 direct routes while using 1,894 transitions. It attains the direct-route limit. It leaves open whether all 809 remaining paths could simultaneously use exactly two transitions. A feasible 1,778-transition layout puts the unrestricted optimum in $[1618,1778]$ under these assumptions. The lower bound depends on the port pairing, board, port poses and curvature constraint. It does not require the candidate library.

## S2.5 Exact minimum in the recorded library

Let $K_i$ denote the complete curves available for connection $i$ and $c_{ik}$ their integer transition counts. The [24 archived inputs](library_inputs.csv) supply 24,576 entries. Hashing canonical full-route records **within each connection** leaves 9,427 options. The restriction permits new combinations of full curves across boards. It does not generate new shapes by joining fragments. The optimization is

$$
\min\sum_i\sum_{k\in K_i} c_{ik}x_{ik},\qquad
\sum_{k\in K_i}x_{ik}=1,\qquad
x_{ik}+x_{jl}\le1\quad\text{for incompatible pairs},\quad x_{ik}\in\{0,1\}.
$$

A conflict is supported by two pieces that cannot coexist under the recorded geometric tests. The full checker replayed 62,871 witnessed exclusions, checked the selected board independently and found zero violations and zero unresolved clearance pairs. Choosing each route's cheapest option independently gives only 1,723. No options were eliminated by the recorded support test.

For any clique $C$ of mutually exclusive options, a feasible solution pays at most one nonnegative integer price $p_C$. Use a positive integer scale $S$. The minimum over a single route of its scaled cost plus the prices attached to an option cannot exceed the corresponding value for the actual choice. Summing these inequalities and bounding the prices paid by $\sum_C p_C$ gives the integer lower bound

$$
B=\left\lceil
\frac{\displaystyle\sum_i\min_{k\in K_i}\left(S c_{ik}+\sum_{C\ni(i,k)} p_C\right)-\sum_C p_C}{S}
\right\rceil .
$$

The [reduced arithmetic certificate](reduced_certificate.json) retains the cost vectors, selected indices, 77 positive-price cliques and their 1,708 distinct cross-connection exclusions. Pairs of options for a single connection are automatically exclusive. With $S=10^7$ the priced minimum sum is 18,570,000,000 and the price deduction is 790,000,000. The bound is 1,778 exactly at the root. The selected board has the same cost. Additional valid exclusions omitted from the bound could only shrink the feasible set. The separate whole-board feasibility test is essential.

| Transitions on a route | 0 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| Selected routes | 209 | 675 | 132 | 8 |

The gap to the general lower bound is $2(215-209)+132+2(8)=160$. The first term reflects the six fewer direct routes and the rest count transitions beyond two on non-direct routes. This decomposition describes the selected solution. It does not prove where further improvements are physically possible.

The first input already used 1,778 transitions. The selection changed 204 routes and reduced total length from 126,072.8723 to 126,056.6370 mm. The certificate covers the transition objective in this library. It makes no optimality claim for length, maximum per-route cost, optical loss or a larger design space. The arithmetic is integer-exact conditional on the geometric exclusions. The geometric tests use the archived numerical tolerances and leave fabrication robustness open.

## S2.6 Verification files

[Bound results](bound_audit.json) contain the interval maxima, counts of maximizers, corner checks, hash identities and price arithmetic. [The portable check](check_bounds.py) needs only Python's standard library and the supplied tables. [The full data audit](audit_geometry.py) reconstructs the option costs and selected curves from their sources. [The archived geometry log](geometry_verification.log) records the original independent solver-free replay. The [reproduction guide](README.md) distinguishes the three checks and lists the required directories.

