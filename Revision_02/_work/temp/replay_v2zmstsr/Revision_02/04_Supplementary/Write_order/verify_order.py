"""Check an illustrative write-order cycle for the archived O0 layout.
No simulation or route search. Requires only Python 3.10+ standard libraries.

python verify_order.py                       # compare against the original research folders
python verify_order.py --export             # rebuild these CSVs from the research folders
python verify_order.py --standalone         # verify the extracted segments only
"""
import argparse
import csv
import hashlib
import io
import json
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[3] / 'experiments/optimize_1024/result/routes_ramp.json'
DIGEST = '2085cb2507fa1202e3116ccbefea6fbcb6d74416edb3a10d66e3b21960f5d624'
SEGMENTS = HERE / 'O0_segments.csv'
EVENTS = HERE / 'O0_projected_crossings.csv'
FIELDS = 'route_id,part_index0,primitive_index0,x0_mm,y0_mm,x1_mm,y1_mm,z_um'.split(',')
COLS = ('point,x_mm,y_mm,z9_um,z341_um,gap_um,'
        'min_endpoint_distance_mm,first_from_positive_z,second_from_positive_z').split(',')
# The minimal witness only needs two pairs of constant-height lines.
KEYS = ((9, 2, 0), (341, 2, 4), (9, 0, 0), (341, 2, 0))


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def extract():
    data = SRC.read_bytes()
    require(hashlib.sha256(data).hexdigest() == DIGEST, 'Unexpected source file')
    valid = json.loads(SRC.with_name('validation.json').read_bytes())
    require(valid['board_sha256'] == DIGEST and valid['lifts'] == 1778
            and valid['same_plane_crossings'] == 0, 'Layout identity mismatch')
    board = json.loads(data, parse_float=D)
    routes = {r['route_id']: r for r in board['routes']}
    require(board['units'] == 'mm' and len(routes) == 1024, 'Unexpected units or dataset')
    out = []
    for r, i, j in KEYS:
        p = routes[r]['parts'][i]
        q = p['primitives'][j]
        require(p['kind'] == 'flat' and q['kind'] == 'line', 'Expected a flat line')
        out.append((r, i, j, *q['p0'], *q['p1'], p['z_mm'] * 1000))
    return out


def check(rows):
    require(tuple(tuple(r[:3]) for r in rows) == KEYS, 'Wrong segment IDs')
    result = []
    for label, a, b in (('A', rows[0], rows[1]), ('B', rows[2], rows[3])):
        _, _, _, x, y0, x1, y1, za = a
        _, _, _, u0, y, u1, v1, zb = b
        require(x == x1 and y == v1, 'Projected lines should be perpendicular')
        # Strictly positive margin excludes tangencies and endpoint coincidences.
        margin = min(x - min(u0, u1), max(u0, u1) - x,
                     y - min(y0, y1), max(y0, y1) - y)
        require(margin > 0 and za != zb, 'No transverse interior crossing at distinct depths')
        first, second = (9, 341) if za < zb else (341, 9)
        result.append((label, x, y, za, zb, abs(za - zb), margin, first, second))
    require(result[0][1:3] != result[1][1:3], 'Need distinct projected points')
    require(result[0][-2:] == result[1][-2:][::-1], 'Ordering does not reverse')
    return result


def encode(fields, rows):
    out = io.StringIO(newline='')
    w = csv.writer(out, lineterminator='\n')
    w.writerow(fields)
    for row in rows:
        w.writerow([format(v.normalize(), 'f') if isinstance(v, D) else v for v in row])
    return out.getvalue()


def main():
    args = argparse.ArgumentParser(description=__doc__)
    group = args.add_mutually_exclusive_group()
    group.add_argument('--export', action='store_true')
    group.add_argument('--standalone', action='store_true')
    opt = args.parse_args()
    if opt.standalone:
        with SEGMENTS.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f)
            require(next(reader) == FIELDS, 'Mismatched columns')
            rows = [(*map(int, r[:3]), *map(D, r[3:])) for r in reader]
    else:
        rows = extract()
        print('Original O0 SHA-256 verified.')
    events = check(rows)
    for name, data in [(SEGMENTS, encode(FIELDS, rows)), (EVENTS, encode(COLS, events))]:
        if opt.export:
            name.write_text(data, encoding='utf-8', newline='')
        require(name.read_text(encoding='utf-8-sig') == data, 'Mismatch: ' + name.name)
    print(encode(COLS, events).rstrip())
    print('Conditional write-order cycle confirmed. No inference of fabrication failure.')


if __name__ == '__main__':
    main()
