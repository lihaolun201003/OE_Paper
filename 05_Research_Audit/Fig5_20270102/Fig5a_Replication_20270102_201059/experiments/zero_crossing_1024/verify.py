"""Check exported files, recompute all continuous clearances, and tabulate the two boards."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import math

import certify
from paths import AUDIT, restore
from reproduce import MODE, EXPECTED

ROOT = Path(__file__).resolve().parent
RESULT = ROOT / 'result'
CONTROL = AUDIT / 'variable_radius'


def check(condition, why):
    if not condition:
        raise ValueError(why)


def read(file):
    return json.loads(file.read_text(encoding='utf-8-sig'))


def rows(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def board(folder):
    routes = read(folder / 'routes_l3d.json')['routes']
    data = {r['route_id']:r for r in routes}
    check(len(routes) == 1024 and set(data) == set(range(1,1025)), 'route IDs')
    return data


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    h = sha(RESULT/'routes_l3d.json')
    report = read(RESULT/'validation.json')
    native = read(RESULT/'engineering/validation.json')
    vbr = read(RESULT/'supplementary/validation.json')
    loss = read(RESULT/'optics.json')
    cert = read(RESULT/'clearance.json')
    check(h == EXPECTED == report['geometry_sha256'] == native['routes_file_sha256']
          == vbr['routes_sha256'] == loss['geometry_sha256'] == cert['geometry_sha256'], 'SHA256')
    check(report['zero_crossing_pass'] and report['independent_crossings'] == 0 and
          native['validation_pass'] and native['violation_count'] == 0 and
          native['counts']['same_plane_crossings'] == 0 and
          native['counts']['routed'] == 1024 and native['counts']['failed'] == 0 and
          native['manual_policy'] == 'fully_optimizable', 'G3')
    check(vbr['supplementary_pass'] and vbr['summary']['checks_passed'] == 11 and
          vbr['summary']['same_plane_crossings'] == 0, 'supplementary checks')
    final_events = rows(RESULT/'crossing_events.csv')
    final_hits = Counter(float(e['z_mm']) for e in final_events)
    check(loss['events'] == loss['pairs'] == 0 and not final_events
          and not rows(RESULT/'optical_events.csv'), 'event lists')
    check(sha(RESULT/'process_rules.json') == cert['rules_sha256'], 'process hash')
    frozen = ROOT.parents[1]/'1217-report-materials/experiments/variable_bend_radius_1024/00_baseline_frozen'
    for name in ['process_rules.json','physical_layer_stack.json']:
        check(sha(RESULT/name) == sha(frozen/name), name)
    old, new = board(CONTROL), board(RESULT)
    schedule = restore(MODE, ROOT/'evidence/final.txt')
    fields = ['source_endpoint','target_endpoint','source_side','target_side','source_row',
              'target_row','start_z_mm','end_z_mm','plane','manual_group']
    for rid, r in new.items():
        check(all(r[k] == old[rid][k] for k in fields), f'identity {rid}')
        parts, expected = r['parts'], schedule[rid]
        check(len(parts) == len(expected) and
              all(all(a[k] == v for k,v in e.items()) for a,e in zip(parts,expected)), f'geometry {rid}')
        for side, key in [(0,'p0'),(-1,'p1')]:
            coord = lambda obj: obj['parts'][side]['primitives'][side][key]
            check(math.dist(coord(old[rid]), coord(r)) < 1e-7, f'port {rid}')
    result = certify.certify(list(new.values()))
    check(result['clearance_pass'] and cert['clearance_pass'], 'continuous clearance')
    baseline_events = rows(CONTROL/'crossing_events.csv')
    check(len(baseline_events) == 1266, 'baseline count')
    baseline_pairs = {tuple(sorted((int(e['route_a']),int(e['route_b'])))) for e in baseline_events}
    control = certify.certify(list(old.values()))
    check({tuple(sorted((p['a'][0],p['b'][0]))) for p in control['problems']} == baseline_pairs
          and len(baseline_pairs) == control['violation_pairs'] == 1214, 'positive control')
    hits = Counter(float(e['z_mm']) for e in baseline_events)
    levels = sorted(read(RESULT/'layer_planes.json')['planes'], key=lambda p:p['z_mm'])
    check(len(levels)==20 and {p['z_mm'] for p in levels} == {
        part['z_mm'] for r in new.values() for part in r['parts'] if part['kind']=='flat'},'physical levels')
    with (RESULT/'layers.csv').open('w', encoding='utf-8-sig', newline='') as f:
        out = csv.writer(f)
        out.writerow(['plane','z_mm','baseline_events','final_events','flat_parts','routes_on_plane','primary_routes'])
        for p in levels:
            z = p['z_mm']
            ids = [r['route_id'] for r in new.values() for flat in r['parts']
                   if flat['kind']=='flat' and flat['z_mm']==z]
            check(p['assigned']==sum(r['target_z_mm']==z for r in new.values()),'assignment')
            out.writerow([p['label'],z,hits[z],final_hits[z],len(ids),len(set(ids)),p['assigned']])
    print('PASS. 1024 pairs, 2048 ports, 20 heights, 0 events. Baseline detected all 1214 crossing pairs.')
    print(h)


if __name__=='__main__':
    main()
