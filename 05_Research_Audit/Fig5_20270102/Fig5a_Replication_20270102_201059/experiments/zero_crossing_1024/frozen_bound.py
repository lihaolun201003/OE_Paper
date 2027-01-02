"""Audit the two frozen interface planes of V2_multi_radius_s1 (stdlib only).

The proof uses boundary order, not the measured event counts. Run with
python -B frozen_bound.py. Writes frozen_bound.json and frozen_pairs.csv here.
"""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import csv
import hashlib
import json


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
SRC = PROJECT / 'LOSS_AWARE_NATIVE_3D_ROUTING_1024/00_baseline_audit/variable_radius'
SIDE = 150
TOL = 1e-7


def check(ok, message):
    if not ok:
        raise ValueError(message)


def coordinate(side, point):
    """Clockwise perimeter coordinate from SW, using nominal edge positions."""
    x, y = point
    distance = dict(W=x, N=SIDE-y, E=SIDE-x, S=y)[side]
    along = dict(W=y, N=x, E=SIDE-y, S=SIDE-x)[side]
    check(abs(distance) <= TOL and TOL < along < SIDE-TOL, (side, point))
    return round('WNES'.index(side)*SIDE + along, 7)


def direct_chords(routes):
    levels = defaultdict(dict)
    for r in routes:
        i = r['route_id']
        parts = r['parts']
        n = sum(p['kind'] == 'transition' for p in parts)
        check(n == r['n_transitions'] and (n == 0) == r['direct'], i)
        if n:
            continue
        check(len(parts) == 1 and parts[0]['kind'] == 'flat', i)
        p = parts[0]
        z = p['z_mm']
        check(z == r['start_z_mm'] == r['end_z_mm'] == r['target_z_mm'], i)
        a = coordinate(r['source_side'], p['primitives'][0]['p0'])
        b = coordinate(r['target_side'], p['primitives'][-1]['p1'])
        levels[z][i] = tuple(sorted((a, b)))
    return levels


def alternating(x, y):
    a, b = x
    c, d = y
    return a < c < b < d or c < a < d < b


def certificates(chords):
    """Return a maximum independent set and a matching-size clique partition.

    For [l,r] skip the left endpoint or keep its chord and split at its mate.
    A partition into the same number of cliques certifies the optimum directly,
    even without trusting the interval DP. Such a partition need not exist for
    arbitrary circle graphs. We construct and check it for these two planes.
    """
    order = sorted((x, i) for i, xs in chords.items() for x in xs)
    gap = min(b[0]-a[0] for a, b in zip(order, order[1:]))
    check(gap > 4*TOL, 'ambiguous boundary order')
    last = {i: k for k, (_, i) in enumerate(order)}

    @lru_cache(None)
    def best(l, r):
        if l >= r:
            return ()
        i = order[l][1]
        j = last[i]
        skip = best(l+1, r)
        if j == l or j > r:
            return skip
        return max(skip, (i,) + best(l+1, j-1) + best(j+1, r), key=len)

    keep = sorted(best(0, len(order)-1))
    groups = [[i] for i in keep]

    def compatible(i, group):
        return all(alternating(chords[i], chords[j]) for j in group)

    def pack(left):
        if not left:
            return True
        options = {i: [g for g in groups if compatible(i, g)] for i in left}
        i = min(left, key=lambda v: (len(options[v]), v))
        for g in options[i]:
            g.append(i)
            if pack(left - {i}):
                return True
            g.pop()
        return False

    check(pack(set(chords) - set(keep)), 'no matching clique partition')
    check(all(not alternating(chords[i], chords[j])
              for i, j in combinations(keep, 2)), 'invalid independent set')
    check(sorted(i for g in groups for i in g) == sorted(chords), 'invalid partition')
    check(all(alternating(chords[i], chords[j])
              for g in groups for i, j in combinations(g, 2)), 'invalid clique')
    return keep, groups, gap


def main():
    files = [SRC / name for name in ('routes_l3d.json', 'crossing_events.csv',
                                     'original_contract/SPEC.md')]
    hashes = {p.relative_to(PROJECT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in files}
    routes = json.loads(files[0].read_text(encoding='utf-8-sig'))['routes']
    check(sorted(r['route_id'] for r in routes) == list(range(1, 1025)), 'route IDs')
    levels = direct_chords(routes)
    check({z: len(d) for z, d in levels.items()} == {0.025: 43, 0.525: 49}, 'planes')
    with files[1].open(encoding='utf-8-sig', newline='') as f:
        events = list(csv.DictReader(f))
    check(len(events) == 1266, 'expected 1266 baseline events')
    observed = defaultdict(list)
    for e in events:
        i, j = sorted((int(e['route_a']), int(e['route_b'])))
        observed[float(e['z_mm']), i, j].append(int(e['event_id']))

    pairs, planes = [], []
    for z, chords in sorted(levels.items()):
        keep, groups, gap = certificates(chords)
        forced, extra = 0, 0
        for i, j in combinations(sorted(chords), 2):
            ids = observed[z, i, j]
            if alternating(chords[i], chords[j]):
                forced += 1
                check(len(ids) == 1, (z, i, j, ids))
                pairs.append((z, i, j, *chords[i], *chords[j], ids[0]))
            else:
                extra += len(ids)
        planes.append(dict(z_mm=z, direct_routes=len(chords), min_port_gap_mm=gap,
                           forced_pairs=forced, other_observed_direct_events=extra,
                           max_non_alternating=len(keep), min_routes_to_change=len(chords)-len(keep),
                           non_alternating_example=keep, pairwise_alternating_groups=groups))
    result = dict(
        baseline='V2_multi_radius_s1', input_sha256=hashes,
        scope='原实验 SPEC §2–3 冻结 92 条界面直达的端口配对和全程高度。每条中心线连续、限于 150 mm 方板，同层重叠或相切非法，交叉按路线对逐次计数。',
        proof='从西南角沿西、北、东、南边顺时针展开。四个端口按 ABAB 交替时，由平面分割定理，两条同层板内连线必须相交。每对至少一次。若端口附近有舍入误差，按冻结端口归到板边，误差远小于端口间隔和间距要求。',
        certificate='各层的 pairwise_alternating_groups 把直达路线分为互不重叠的组，组内任意两条端口交替。零交叉最多保留每组一条直达。non_alternating_example 给出达到该数目的无交替子集，仅证明端口组合界可达。',
        limitation='改变直达线路的升降方式后，原交叉下界不再适用。所需改动条数是必要条件，不能保证满足半径、间距和全板其它约束。',
        baseline_events=len(events), lower_bound_if_direct_frozen=len(pairs),
        min_direct_routes_to_change_for_zero=sum(p['min_routes_to_change'] for p in planes),
        planes=planes)
    check([(p['forced_pairs'], p['min_routes_to_change'], p['other_observed_direct_events'])
           for p in planes] == [(66, 18, 10), (77, 23, 12)], 'baseline mismatch')
    with (HERE / 'frozen_pairs.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['z_mm', 'route_a', 'route_b', 'a_first_mm', 'a_second_mm',
                    'b_first_mm', 'b_second_mm', 'baseline_event_id'])
        w.writerows(pairs)
    (HERE / 'frozen_bound.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('PASS: 143 forced pairs with the 92 direct routes frozen. '
          'At least 41 direct routes must change for zero crossings.')


if __name__ == '__main__':
    main()
