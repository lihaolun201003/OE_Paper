"""Export a 1024-route native layout and run the original G3 + VBR audits.

python -B export_check.py OUT --routes SOURCE/routes_l3d.json
python -B export_check.py OUT                         # recheck existing export
python -B export_check.py OUT --require-zero --full  # include all 11 VBR checks

The brief report distinguishes physical validation from achieving zero events.
The original fixed-R15 report is kept unchanged under engineering/.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
VBR = ROOT / '1217-report-materials/experiments/variable_bend_radius_1024'
FROZEN = VBR / '00_baseline_frozen'
BASELINE = ROOT / 'LOSS_AWARE_NATIVE_3D_ROUTING_1024/00_baseline_audit/variable_radius/routes_l3d.json'
sys.path[:0] = [str(ROOT / 'OpticalWaveguideRouter2D'), str(VBR / '02_engine'),
                str(VBR / '04_validation')]
from four_side_1024.fanout1024.coldstart20 import bootstrap

bootstrap.assert_20_height_profile('zero_crossing_1024')
from four_side_1024.fanout1024.native3d import validate_native3d as native
from four_side_1024.fanout1024.xyzrouter import validate_xyz
import validate_candidate as vbr
from vbr import geometry as geom

MODEL = native._build_model(native._model_planes())
IDENTITY = ('route_id', 'plane', 'source_endpoint', 'target_endpoint', 'source_side',
            'target_side', 'relation', 'manual_group', 'layer_role', 'source_row', 'target_row')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=1,
                               default=lambda v: v.tolist()), encoding='utf-8')


def rebuild(original, parts):
    """Build route attributes from the actual part sequence, preserving identities."""
    row = {key: original[key] for key in IDENTITY}
    rid = row['route_id']
    parts = [dict(p) for p in parts]
    if len(parts) % 4 != 1:
        raise ValueError(f'route {rid}: need one direct flat or two fanouts and paired excursions')
    direct = len(parts) == 1
    for i, p in enumerate(parts):
        if p['kind'] != ('transition' if i % 2 else 'flat'):
            raise ValueError(f'route {rid}: non-alternating part {i}')
        if p['kind'] == 'flat':
            lead = not direct and i in (0, len(parts) - 1)
            pid = native._plane_of_z(MODEL, p['z_mm'])
            if pid is None or not p['primitives']:
                raise ValueError(f'route {rid}: bad level or empty flat at {i}')
            p.update(layer_id=1 if lead else pid, length_mm=geom.path_length(p['primitives']),
                     tag='lead' if lead else 'body')
        else:
            p['tag'] = 'fanout' if i in (1, len(parts) - 2) else 'mid'
            p['dz_mm'] = p['z1'] - p['z0']
            length, footprint, theta = native._transition_formula(p)
            p.setdefault('radius_mm', 15.)
            p.setdefault('length_mm', length)
            p.setdefault('footprint_mm', footprint)
            p.setdefault('theta_rad', theta)
    row['parts'] = parts
    info = native.recompute_route(row, MODEL)
    if info['unpaired_mid']:
        raise ValueError(f'route {rid}: unpaired middle transitions {info["unpaired_mid"]}')
    pid = info['primary_plane']
    zs = info['expected_layer_z_sequence']
    row.update(start_z_mm=zs[0], end_z_mm=zs[-1], target_layer=pid, target_plane=pid,
               target_z_mm=info['primary_z'], target_plane_label=MODEL['planes'][pid]['label'],
               needs_transition=not direct, lifted=not direct, direct=direct,
               n_transitions=len(info['transitions']), native_3d=bool(info['mid_entries']),
               n_mid_transitions=len(info['mid_entries']), mid_transitions=info['mid_entries'],
               excursions=info['excursions'], body_heights=info['body_heights'],
               layer_sequence=info['expected_layer_sequence'], layer_z_sequence=zs,
               layers_used=info['expected_layers_used'], z_span_mm=max(zs) - min(zs),
               length_mm=info['length_mm'], xy_length_mm=info['xy_length_mm'],
               lead_source_mm=0. if direct else parts[0]['length_mm'],
               lead_target_mm=0. if direct else parts[-1]['length_mm'])
    return row


def export(parts_by_id: dict[int, list], folder: Path):
    """Write the complete five-file payload. All 1024 route ids must be supplied."""
    folder = Path(folder).resolve()
    frozen = read(FROZEN / 'routes_l3d.json')['routes']
    if set(parts_by_id) != {r['route_id'] for r in frozen}:
        raise ValueError('Expected all 1024 original route ids exactly once')
    if folder in (FROZEN.resolve(), BASELINE.parent.resolve()):
        raise ValueError('Use a new output directory')
    routes = [rebuild(r, parts_by_id[r['route_id']]) for r in frozen]
    by_id = {r['route_id']: r for r in routes}
    folder.mkdir(parents=True, exist_ok=True)
    for name in ('process_rules.json', 'physical_layer_stack.json'):
        shutil.copyfile(FROZEN / name, folder / name)
    planes = read(FROZEN / 'layer_planes.json')
    counts = Counter(r['target_layer'] for r in routes)
    for plane in planes['planes']:
        plane['assigned'] = counts[plane['plane_id']]
    planes['assigned_total'] = sum(counts.values())
    planes['assignment_basis'] = 'Longest body flat. Role names and plans refer to the original design.'
    save(folder / 'layer_planes.json', planes)
    with (FROZEN / 'assignment_1024.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        route = by_id[int(row['route_id'])]
        for field in ('target_layer', 'target_plane_label', 'target_z_mm', 'needs_transition'):
            row[field] = route[field]
        row['direction'] = 'direct' if route['direct'] else (
            'up' if route['parts'][1]['dz_mm'] > 0 else 'down')
    with (folder / 'assignment_1024.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    doc = dict(schema='xyz_joint_g4_routes_v1', experiment='zero_crossing_1024', label=folder.name,
               topology='NON_C4_PER_ROUTE_ASSIGNMENT', manual_geometry='fully_optimizable',
               process_mode='corrected_50um', layer_model='20 heights (18 body and 2 interface)',
               layer_stack=read(folder / 'physical_layer_stack.json'),
               process=read(folder / 'process_rules.json'),
               native_3d=dict(routes_with_mid_transitions=sum(r['native_3d'] for r in routes),
                              mid_transitions=sum(r['n_mid_transitions'] for r in routes)),
               route_count=len(routes), routed=len(routes), failed=0, routes=routes)
    save(folder / 'routes_l3d.json', doc)
    return doc


def recount(routes):
    """Use the VBR analytic intersection kernel independently of the strict D56 index."""
    planes = defaultdict(list)
    errors, events = [], []
    for r in routes:
        rid = r['route_id']
        for i, part in native.flat_parts(r):
            prims = part['primitives']
            issues = geom.chain_errors(prims, radius_min=15., board=150.)
            if issues:
                errors.append([rid, i, issues])
            planes[round(part['z_mm'], 9)].append((rid, i, geom.chain_bbox(prims), prims))
    for z, items in sorted(planes.items()):
        items.sort(key=lambda item: item[2][0])
        for i, (a, pa, box, prims) in enumerate(items):
            for b, pb, box_b, prims_b in items[i + 1:]:
                if box_b[0] > box[2] + 1e-6:
                    break
                if geom.bbox_gap(box, box_b) > 1e-6:
                    continue
                seen = []
                for hit in geom.crossings_between(prims, prims_b):
                    xy = (hit['x'], hit['y'])
                    if any(math.dist(xy, p) < 1e-6 for p in seen):
                        continue
                    seen.append(xy)
                    if a == b or hit['tangent'] or hit['angle_deg'] < 5 - 1e-9:
                        errors.append([a, pa, b, pb, hit])
                    if a != b and not hit['tangent']:
                        events.append(dict(route_a=a, part_a=pa, route_b=b, part_b=pb, z_mm=z,
                                           x_mm=xy[0], y_mm=xy[1], angle_deg=hit['angle_deg']))
    return events, errors


def check(folder: Path, *, full=False):
    """Run the project validator, independently recount, optionally run all VBR checks."""
    folder = Path(folder).resolve()
    path = folder / 'routes_l3d.json'
    routes = read(path)['routes']
    out = folder / 'engineering'
    out.mkdir(exist_ok=True)
    with (out / 'validator.log').open('w', encoding='utf-8') as log:
        raw = validate_xyz.validate_xyz(folder, FROZEN, out, manual_policy='fully_optimizable',
                                        log=lambda msg: print(msg, file=log, flush=True))
    counts = raw['counts']
    contract = vbr.T.process_contract(FROZEN)
    levels = vbr.check_layer_pitch(routes, contract)
    extra = dict(radius=vbr.check_radius(routes), levels=levels,
                 continuity=vbr.check_continuity(routes), lifts=vbr.check_lift_structure(routes, contract),
                 connections=vbr.check_connections(routes, contract), **vbr.check_ports(routes, contract))
    events, errors = recount(routes)
    with (folder / 'crossing_events.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames='route_a part_a route_b part_b z_mm x_mm y_mm angle_deg'.split())
        writer.writeheader()
        writer.writerows(events)
    non15 = sum(abs(p['radius'] - 15) > 1e-6 for r in routes for part in r['parts']
                for p in part.get('primitives', []) if p['kind'] == 'arc')
    radius_only = (non15 > 0 and raw['violation_kinds'] == {'flat_arc_radius_not_r15': non15}
                   and raw['violation_count'] == non15 and raw['contract_pass'])
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    passed = (digest == raw['routes_file_sha256'] and (raw['validation_pass'] or radius_only)
              and counts['routed'] == 1024 and counts['failed'] == 0
              and counts['assignment_primary_mismatch_count'] == 0
              and levels['distinct_levels'] == 20 and all(v['pass_'] for v in extra.values())
              and not errors and len(events) == counts['same_plane_crossings'])
    supplementary = None
    if full:
        audit = vbr.validate(path, folder.name, folder / 'supplementary', theta_min=5., skip_frozen=True)
        supplementary = audit['supplementary_pass'] and audit['summary']['same_plane_crossings'] == len(events)
        passed = passed and supplementary
    result = dict(validation_pass=bool(passed), zero_crossing_pass=bool(passed and not events),
                  geometry_sha256=digest, counts=counts, raw_fixed_R15_validator_pass=raw['validation_pass'],
                  raw_violation_kinds=raw['violation_kinds'], variable_radius_only=radius_only,
                  independent_crossings=len(events), min_angle_deg=min((e['angle_deg'] for e in events), default=None),
                  extra_checks=extra, analytic_errors=errors, supplementary_11_pass=supplementary)
    save(folder / 'validation.json', result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--routes', type=Path, help='rebuild metadata before checking')
    parser.add_argument('--full', action='store_true', help='run the 11 supplementary VBR checks too')
    parser.add_argument('--require-zero', action='store_true')
    args = parser.parse_args()
    if args.routes:
        source = read(args.routes)
        if 'routes' in source:
            if len(source['routes']) != 1024:
                parser.error('expected 1024 routes')
            parts = {int(r['route_id']): r['parts'] for r in source['routes']}
        else:
            parts = {int(k): v for k, v in source.items()}
        export(parts, args.folder)
    result = check(args.folder, full=args.full)
    print(json.dumps({k: result[k] for k in ('validation_pass', 'zero_crossing_pass',
          'raw_fixed_R15_validator_pass', 'raw_violation_kinds', 'independent_crossings',
          'min_angle_deg', 'supplementary_11_pass')}, indent=2))
    return 0 if result['zero_crossing_pass' if args.require_zero else 'validation_pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
