"""Independent, standard-library recount of the five archived board geometries.

No layout search or optical simulation. For the historical platform + symmetric
double-arc transition format only. A crossing is a same-height intersection of
two distinct platform centerlines. Separate 3-D clearance validation is required.
"""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

HOME = Path(__file__).resolve().parent
MAIN = ['C4', 'E3', 'V2', 'Z8204']
ORDER = MAIN + ['G4']
LABEL = dict(C4='Baseline', E3='Direction-aware layer assignment',
             V2='Geometric routing optimization', Z8204='Crossing-free 3D routing',
             G4='Shared G4 input (audit only)')
LEVELS = list(range(-325, 626, 50))
EPS = 1e-8
JOIN = 1e-4  # mm, per pair and physical level
FIELDS = 'layout route_id seq kind x0 y0 z0 x1 y1 z1 cx cy radius sweep'.split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def write_table(path, names, rows):
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(names)
        writer.writerows(rows)


def normalize(path, board, ports):
    """Import flat primitives and symmetric vertical transitions, discarding summary fields."""
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    ids = sorted(r['route_id'] for r in data['routes'])
    require(ids == sorted(ports), (board, 'missing or duplicate net ID'))
    for route in data['routes']:
        rid = route['route_id']
        for k in ('source_endpoint', 'target_endpoint', 'source_side', 'target_side', 'relation'):
            require(route[k] == ports[rid][k], (board, rid, k))
        index = 0
        for part in route['parts']:
            if part['kind'] == 'transition':
                yield [board, rid, index, 'T', *part['start'][:2], part['z0'],
                       *part['end'][:2], part['z1'], '', '', part['radius_mm'], '']
                index += 1
            else:
                require(part['kind'] == 'flat', (board, rid, part['kind'], 'unsupported geometry'))
                for q in part['primitives']:
                    z = part['z_mm']
                    require(q['kind'] in ('line', 'arc'), q['kind'])
                    arc = q['kind'] == 'arc'
                    params = [*q['center'][:2], q['radius'], q['sweep']] if arc else ['']*4
                    yield [board, rid, index, 'A' if arc else 'L', *q['p0'][:2], z,
                           *q['p1'][:2], z, *params]
                    index += 1


def dot(a,b):
    return a.real*b.real + a.imag*b.imag


def wedge(a,b):
    return a.real*b.imag - a.imag*b.real


class Piece:
    def __init__(self, values):
        board, rid, seq, self.kind, x,y,z,u,v,w,cx,cy,r,a = values
        self.id, self.seq = int(rid), int(seq)
        self.p, self.q = complex(float(x),float(y)), complex(float(u),float(v))
        self.z, self.w = float(z), float(w)
        self.h = round(1000*self.z)
        self.r, self.a = float(r or 0), float(a or 0)
        key = (board,self.id,self.seq)
        require(self.kind in 'LAT' and len(self.kind)==1, key)
        for height in [self.z, self.w]:
            k = round(1000*height)
            require(k in LEVELS and abs(k/1000-height)<EPS, (key,'height'))
        require(abs(self.q-self.p)>1e-12, (key,'degenerate'))
        require(self.kind == 'L' or self.r>=15-EPS, (key,'radius'))
        points = [self.p,self.q]
        self.arc = self.kind == 'A'
        dz = abs(self.w-self.z)
        if self.kind == 'T':
            require(0<dz<=0.45+EPS, (key,'lift'))
            span = math.sqrt(dz*(4*self.r-dz))
            require(abs(abs(self.q-self.p)-span)<1e-7, (key,'transition span'))
            self.length = 4*self.r*math.asin(math.sqrt(dz/(4*self.r)))
        else:
            require(dz<EPS,(key,'non-horizontal'))
            self.length = abs(self.q-self.p)
        if self.arc:
            self.c = complex(float(cx),float(cy))
            require(0<abs(self.a)<=math.pi+EPS, (key,'sweep'))
            v0,v1 = self.p-self.c,self.q-self.c
            require(abs(abs(v0)-self.r)<EPS and
                    abs(v0*complex(math.cos(self.a),math.sin(self.a))-v1)<EPS, (key,'arc'))
            self.length = self.r*abs(self.a)
            for direction in (1,-1,1j,-1j):
                pt = self.c + self.r*direction
                if self.on(pt):
                    points.append(pt)
        self.xmin = min(p.real for p in points)
        self.xmax = max(p.real for p in points)
        self.ymin = min(p.imag for p in points)
        self.ymax = max(p.imag for p in points)
        require(min(self.xmin,self.ymin)>=-EPS and max(self.xmax,self.ymax)<=150+EPS,
                (key,'substrate'))

    def tangent(self,pt):
        if self.arc:
            return (pt-self.c)*(1j if self.a>0 else -1j)/self.r
        return (self.q-self.p)/abs(self.q-self.p)

    def on(self,pt):
        if not self.arc:
            return dot(pt-self.p,self.q-self.p)>=-EPS and dot(pt-self.q,self.p-self.q)>=-EPS
        u,v = self.p-self.c,pt-self.c
        angle = math.atan2(wedge(u,v),dot(u,v))
        if self.a<0:
            angle = -angle
        if angle < -1e-9:
            angle += math.tau
        return -1e-9<=angle<=abs(self.a)+1e-9


def candidates(a,b):
    if a.arc and not b.arc:
        a,b = b,a
    if not b.arc:
        u,v = a.q-a.p,b.q-b.p
        det = wedge(u,v)
        if abs(det)>1e-12:
            yield a.p + u*(wedge(b.p-a.p,v)/det)
        return
    if not a.arc:
        u = a.tangent(a.p)
        foot = a.p+u*dot(b.c-a.p,u)
        square = b.r**2-abs(foot-b.c)**2
        if square<0:
            return
        offset = u*math.sqrt(square)
    else:
        d = abs(b.c-a.c)
        if d<1e-12 or d>a.r+b.r+EPS or d<abs(a.r-b.r)-EPS:
            return
        u = (b.c-a.c)/d
        x = 0.5*(d+(a.r-b.r)*(a.r+b.r)/d)
        foot = a.c+x*u
        square = a.r**2-x**2
        if square<0:
            return
        offset = 1j*u*math.sqrt(square)
    yield foot-offset
    yield foot+offset


def recount_level(pieces):
    # Bounding-box sweep, then exact line/line, line/arc and arc/arc tests.
    active, points = [],defaultdict(list)
    for a in sorted(pieces,key=lambda p:p.xmin):
        active = [b for b in active if b.xmax+EPS>=a.xmin]
        for b in active:
            if b.id==a.id or b.ymax+EPS<a.ymin or a.ymax+EPS<b.ymin:
                continue
            pair = tuple(sorted((a.id,b.id)))
            for xy in candidates(a,b):
                if not (a.on(xy) and b.on(xy)):
                    continue
                if any(abs(xy-other)<=JOIN for other in points[pair]):
                    continue
                points[pair].append(xy)
                c = min(1.0,abs(dot(a.tangent(xy),b.tangent(xy))))
                angle = math.degrees(math.acos(c))
                require(angle>1e-5, ('tangency',pair,xy))
                yield (a.h,*pair,xy.real,xy.imag,angle)
        active.append(a)


def measure(name, rows, ports):
    paths = defaultdict(list)
    for row in rows:
        p = Piece(row)
        paths[p.id].append(p)
    require(set(paths)==set(ports), (name,'incomplete board'))
    planes, channel = defaultdict(list),{}
    normals = dict(E=-1,W=1,N=-1j,S=1j)
    for rid in sorted(paths):
        route = sorted(paths[rid],key=lambda p:p.seq)
        spec = ports[rid]
        start = complex(float(spec['source_x_mm']),float(spec['source_y_mm']))
        dest = complex(float(spec['target_x_mm']),float(spec['target_y_mm']))
        h = float(spec['interface_z_mm'])
        heading = normals[spec['source_side']]
        for i,p in enumerate(route):
            require(p.seq==i and abs(p.p-start)<1e-7 and abs(p.z-h)<EPS
                    and abs(p.tangent(p.p)-heading)<1e-7, (name,rid,i,'discontinuity'))
            if p.kind!='T':
                planes[p.h].append(p)
            h,start,heading = p.w,p.q,p.tangent(p.q)
        require(abs(start-dest)<1e-7 and abs(h-float(spec['interface_z_mm']))<EPS
                and abs(heading+normals[spec['target_side']])<1e-7, (name,rid,'target'))
        channel[rid] = (sum(p.kind=='T' for p in route),
                        math.fsum(p.length for p in route),
                        math.fsum(abs(p.w-p.z) for p in route))
    events = sorted(e for h in LEVELS for e in recount_level(planes[h]))
    inc = Counter(rid for e in events for rid in e[1:3])
    require(sum(inc.values())==2*len(events),'incidence')
    by_pair = set(e[1:3] for e in events)
    totals = [len(channel),len(events),len(by_pair),sum(v[0] for v in channel.values()),
              round(math.fsum(v[1] for v in channel.values())/1000,9)]
    per_route = [(name,i,ports[i]['relation'],inc[i],t,round(l,9),round(v,8))
                 for i,(t,l,v) in channel.items()]
    return totals,per_route,events


def load_ports():
    with (HOME/'data'/'port_map.csv').open(encoding='utf-8-sig') as f:
        data = list(csv.DictReader(f))
    ports = {int(row['route_id']):row for row in data}
    require(len(data)==1024 and set(ports)==set(range(1,1025)), 'netlist')
    require(len({p[k+'_endpoint'] for p in data for k in ['source','target']})==2048,'ports')
    return ports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('recount_output'), help='A new directory')
    parser.add_argument('--raw',type=Path,help='Read C4.json, E3.json, V2.json, Z8204.json from this folder. If present also read G4.json.')
    args = parser.parse_args()
    ports = load_ports()
    shape = defaultdict(list)
    checks = json.loads((HOME/'data'/'inputs.json').read_text(encoding='utf-8'))
    require(hashlib.sha256((HOME/"data/port_map.csv").read_bytes()).hexdigest()==checks["port_map_sha256"],"damaged port table")
    if not args.raw or not (args.raw/"G4.json").is_file():
        path = HOME/'data'/'primitives.csv.gz'
        require(hashlib.sha256(path.read_bytes()).hexdigest()==checks['primitives_sha256'],'damaged input')
        with gzip.open(path,'rt',encoding='utf-8',newline='') as f:
            reader = csv.reader(f)
            require(next(reader)==FIELDS,'unexpected columns')
            for row in reader:
                shape[row[0]].append(row)
    records, detail, events, levels, matches = [], [], [], [], {}
    previous = None
    for name in ORDER:
        if args.raw and (name!="G4" or (args.raw/"G4.json").is_file()):
            path = args.raw/(name+'.json')
            inp = normalize(path,name,ports)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        else:
            inp = shape[name]
            digest = None
        total,per_route,points = measure(name,inp,ports)
        freq = Counter(e[0] for e in points)
        levels.extend((name,h,freq[h]) for h in LEVELS)
        detail.extend(per_route)
        events.extend((name,*point) for point in points)
        pct = '' if name=='G4' or previous is None else round(100*(previous-total[1])/previous,8) if previous else ''
        previous = total[1]
        records.append([name,LABEL[name],*total,pct])
        expected = checks['boards'][name]
        matches[name] = dict(metrics_equal=total==expected['reference_totals'],
                             raw_sha256=digest, raw_bytes_equal=(digest==expected['sha256']) if digest else None)
        print(name, total, 'reference metrics:', matches[name]['metrics_equal'])
    args.out.mkdir(parents=True,exist_ok=False)
    header = ['layout','strategy','channels','same_height_crossings','unordered_pairs','transitions',
              'length_m','reduction_vs_previous_displayed_pct']
    write_table(args.out/'Fig5a.csv',header,records[:4])
    write_table(args.out/'Shared_G4.csv',header,records[4:])
    write_table(args.out/'Channels.csv','layout route_id relation crossing_incidence transitions length_mm vertical_travel_mm'.split(),detail)
    write_table(args.out/'Events.csv','layout z_um route_a route_b x_mm y_mm acute_angle_deg'.split(),events)
    write_table(args.out/'Levels.csv','layout z_um events'.split(),levels)
    (args.out/'checks.json').write_text(json.dumps(matches,indent=2),encoding='utf-8')
    if not all(s['metrics_equal'] for s in matches.values()):
        raise SystemExit('Metrics differ from historical references. Retain the observations and investigate.')


if __name__=='__main__':
    main()
