"""Replay fundamental-mode loss using the project's archived RSoft candidate model.

python -B optics.py result
python -B optics.py path/to/copy-of-1266 --verify-1266

All per-route terms and analytic crossings are regenerated from routes_l3d.json.
Geometry validity and fabrication feasibility are outside this optical budget.
"""
import argparse
import ast
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import tempfile
import zipfile

import numpy as np
from shapely import box, STRtree

STUDY = Path(__file__).resolve().parents[2] / 'LOSS_AWARE_NATIVE_3D_ROUTING_1024'
ARCHIVE = STUDY / '01_optical_model/source_snapshot.zip'
G4 = STUDY / '00_baseline_audit/G4/crossing_events.csv'
CONTROL = STUDY / '00_baseline_audit/variable_radius'
EVENT_COLUMNS = ('event_id route_a route_b z_mm x_mm y_mm angle_deg s_a_mm s_b_mm '
                 'kappa_a_mm_inv kappa_b_mm_inv branch structure loss_a_db loss_b_db '
                 'pressure_a_db pressure_b_db').split()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def snapshot(dest):
    # Follow replay_best.py and load only the three mapping functions. This
    # avoids importing the original simulator's command-line launch code.
    digest = sha(ARCHIVE)
    env = json.loads((STUDY / '00_baseline_audit/environment.json').read_text(encoding='utf-8'))
    if digest != env['snapshot_sha256']:
        raise ValueError('Source snapshot does not match the archived environment')
    with zipfile.ZipFile(ARCHIVE) as z:
        for name in z.namelist():
            if name.startswith(('optics/', 'RSoft_FINAL/', 'phase4/scripts/analytic_geometry.py',
                                'phase4/scripts/geometry_mapping.py')):
                z.extract(name, dest)
    model = next((dest / 'optics/10_optical_database').glob('*/optical_model.py'))
    db = load('candidate', model)
    geom = load('analytic', dest / 'phase4/scripts/analytic_geometry.py')
    mapping = dest / 'phase4/scripts/geometry_mapping.py'
    tree = ast.parse(mapping.read_text(encoding='utf-8'))
    tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef)
                 and n.name in ('route_parts', 'analytic_events', 'foot')]
    ns = dict(np=np, math=math, defaultdict=defaultdict, box=box, STRtree=STRtree,
              bounds=geom.bounds, intersections=geom.intersections, length=geom.length)
    exec(compile(tree, str(mapping), 'exec'), ns)
    receipt = dict(model=db.VERSION, snapshot_sha256=digest, model_sha256=sha(model),
                   database_sha256=sha(model.with_name('database.json')),
                   engineering_model_sha256=sha(db.MODEL_FILE), legacy_model_sha256=sha(db.LEGACY_PATH),
                   g4_curved_reference_sha256=sha(G4))
    return db, ns, receipt


def single_lift_costs(legacy):
    costs = []
    for step in range(1, 10):
        height = step * 50
        lift = legacy.s_bend_loss(height, 'fund')
        theta = math.acos(1 - height / 30000)
        length, footprint = 30 * theta, 30 * math.sin(theta)
        propagation = .005 * (length - footprint)
        costs.append(dict(steps=step, height_um=height, length_mm=length, footprint_mm=footprint,
                          complete_lift_db=lift['value'], incremental_propagation_db=propagation,
                          excess_over_equal_projection_db=lift['value'] + propagation,
                          numerical_uncertainty_db=lift['numerical_uncertainty']))
    return costs


def score_events(db, events):
    # The only directional curved correction in replay_best is matched by
    # geometry and ordered route ids, never by an event index.
    with G4.open(encoding='utf-8-sig', newline='') as f:
        qualified = [e for e in csv.DictReader(f)
                     if abs(float(e['loss_a_db']) - float(e['loss_b_db'])) > 1e-9]
    keys = 'route_a route_b x_mm y_mm z_mm angle_deg kappa_a_mm_inv kappa_b_mm_inv'.split()
    by_id = defaultdict(list)
    for e in events:
        angle = e['angle_deg']
        solver = 'BeamPROP' if angle < 40 else 'FullWAVE'
        record = db.crossing_loss(angle, 'fund', dict(structure='line_line', solver=solver))
        if record['value'] is None or not 5 <= angle <= 90:
            raise ValueError(f'Crossing outside the engineering model: {e}')
        width = record['numerical_sensitivity_db'] + record['validation_error_db']
        matched = next((ref for ref in qualified if all(
            abs(float(e[k]) - float(ref[k])) < 1e-6 for k in keys)), None)
        for side in ('a', 'b'):
            loss_key, width_key = f'loss_{side}_db', f'pressure_{side}_db'
            e[loss_key] = record['value'] if matched is None else float(matched[loss_key])
            e[width_key] = width if matched is None else float(matched[width_key])
            by_id[e[f'route_{side}']].append((e[loss_key], e[width_key]))
    return by_id


def evaluate(db, ns, routes):
    if len(routes) != 1024 or {int(r['route_id']) for r in routes} != set(range(1, 1025)):
        raise ValueError('Expected all 1024 route IDs exactly once')
    heights = Counter()
    for r in routes:
        for t in r['parts']:
            if t['kind'] == 'transition':
                h = abs(t['z1'] - t['z0']) * 1000
                if (abs(h - round(h)) > 1e-6 or round(h) not in range(50, 451, 50)
                        or t['radius_mm'] != 15
                        or abs(t['length_mm'] - 30 * math.acos(1 - h / 30000)) > 1e-7):
                    raise ValueError(f'Unsupported transition on route {r["route_id"]}: {t}')
                heights[round(h)] += 1
    metrics, levels = ns['route_parts'](routes)
    events = ns['analytic_events'](levels)
    by_id = score_events(db, events)
    rows = []
    for i, m in sorted(metrics.items()):
        terms, lifts, _ = db.legacy()._route_terms(dict(m, crossings=[]), 'fund')
        prop, bend, lift = (terms[k]['value'] for k in ('propagation', 'planar_bend', 's_bend'))
        if None in (prop, bend, lift):
            raise ValueError(f'Unsupported optical terms on route {i}: {terms}')
        cross = sum(x for x, _ in by_id[i])
        width = sum(t['numerical_uncertainty'] for t in lifts) + sum(w for _, w in by_id[i])
        total = prop + bend + lift + cross
        rows.append(dict(route_id=i, length_mm=m['length_mm'], propagation_db=prop,
                         planar_bend_db=bend, complete_lift_db=lift, crossing_db=cross,
                         total_db=total, crossings=len(by_id[i]), pressure_low_db=total - bend - width,
                         pressure_high_db=total + width, transmission=10 ** (-total / 10),
                         lift_count=len(lifts)))
    return rows, events, heights


def summarize(rows, events, heights):
    def values(key):
        return np.array([r[key] for r in rows], dtype=float)

    total, length = values('total_db'), values('length_mm')
    eta = values('transmission').mean()
    return dict(routes=len(rows), routed_fraction=len(rows) / 1024, events=len(events),
                pairs=len({(e['route_a'], e['route_b']) for e in events}),
                min_angle_deg=min((e['angle_deg'] for e in events), default=None),
                mean_db=total.mean(), median_db=np.median(total), p95_db=np.percentile(total, 95),
                p99_db=np.percentile(total, 99), max_db=total.max(), min_db=total.min(),
                worst_route_id=rows[int(total.argmax())]['route_id'],
                propagation_db=values('propagation_db').mean(), planar_db=values('planar_bend_db').mean(),
                lift_db=values('complete_lift_db').mean(), crossing_db=values('crossing_db').mean(),
                eta=eta, equivalent_db=-10 * np.log10(eta), stress_low_db=values('pressure_low_db').mean(),
                stress_high_db=values('pressure_high_db').mean(), total_length_mm=length.sum(),
                max_length_mm=length.max(), mean_length_mm=length.mean(), lift_count=heights.total(),
                lift_heights_um=dict(sorted(heights.items())), max_lifts_per_route=max(r['lift_count'] for r in rows))


def compare_control(rows, result, events):
    ref_path = CONTROL / 'per_route_loss.csv.gz'
    with gzip.open(ref_path, 'rt', encoding='utf-8-sig', newline='') as f:
        ref = {int(r['route_id']): r for r in csv.DictReader(f)}
    def event_key(e):
        return (int(e['route_a']), int(e['route_b']),
                *(round(float(e[k]), 6) for k in ('x_mm', 'y_mm', 'z_mm')))

    event_path = CONTROL / 'crossing_events.csv'
    with event_path.open(encoding='utf-8-sig', newline='') as f:
        event_ref = {event_key(e): e for e in csv.DictReader(f)}
    actual = {event_key(e): e for e in events}
    differences = len(event_ref.keys() ^ actual.keys())
    angle_error = max((abs(float(e['angle_deg']) - float(event_ref[k]['angle_deg']))
                       for k, e in actual.items() if k in event_ref), default=None)
    expected = json.loads((CONTROL / 'raw_replay.json').read_text(encoding='utf-8'))
    errors = {k: max(abs(r[k] - float(ref[r['route_id']][k])) for r in rows) for k in ref[1]}
    deltas = {k: abs(result[k] - v) for k, v in expected.items() if isinstance(v, (float, int))}
    passed = (len(ref) == len(rows) and max(*errors.values(), *deltas.values()) < 2e-8
              and differences == 0 and angle_error is not None and angle_error < 1e-7)
    return dict(passed=bool(passed), reference_sha256=sha(ref_path),
                event_reference_sha256=sha(event_path), event_key_differences=differences,
                max_angle_error_deg=angle_error,
                maximum_route_errors=errors, absolute_summary_errors=deltas)


def replay(folder, verify_1266=False):
    folder = Path(folder).resolve()
    if folder.is_relative_to(STUDY):
        raise ValueError('Use a copy of the input geometry outside the historical study')
    raw = (folder / 'routes_l3d.json').read_bytes()
    routes = json.loads(raw.decode('utf-8-sig'))['routes']
    with tempfile.TemporaryDirectory() as tmp:
        db, ns, result = snapshot(Path(tmp))
        rows, events, heights = evaluate(db, ns, routes)
        result.update(summarize(rows, events, heights))
        result.update(geometry_sha256=hashlib.sha256(raw).hexdigest(), mode_scope='fund',
                      wavelength_nm=1310, core_um=[7, 7], propagation_coefficient_db_per_mm=.005,
                      single_lift_costs=single_lift_costs(db.legacy()),
                      scope='Engineering insertion-loss estimate. No calibrated board crosstalk or fabrication claim.')
    if verify_1266:
        result['control_1266'] = compare_control(rows, result, events)
    for name, data, fields in [('per_route_loss.csv', rows, list(rows[0])),
                               ('optical_events.csv', events, EVENT_COLUMNS)]:
        with (folder / name).open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(data)
    (folder / 'optics.json').write_text(json.dumps(result, indent=2, allow_nan=False), encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--verify-1266', action='store_true')
    args = parser.parse_args()
    summary = replay(args.folder, args.verify_1266)
    print(json.dumps({k: summary[k] for k in ('events', 'pairs', 'mean_db', 'p95_db', 'max_db',
                                             'lift_count', 'lift_db', 'crossing_db')}, indent=2))
    if args.verify_1266:
        print('Control maximum absolute route error in dB:',
              summary['control_1266']['maximum_route_errors']['total_db'])
        if not summary['control_1266']['passed']:
            raise SystemExit('1266 control failed')
