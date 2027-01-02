"""Replay the 1024-channel zero solution into a new directory, optionally re-solving it."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / 'evidence'
MODE = 'jitter5'
EXPECTED = 'be0e5e2557f6112ce7fe34983a1f6de20a672d51d5283d1708d72d6df4ce8aec'


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def run(binary, *args, log=None):
    cmd = [str(binary), *map(str, args)]
    if log is None:
        subprocess.run(cmd, cwd=HERE, check=True)
    else:
        with log.open('w', encoding='utf8') as stream:
            subprocess.run(cmd, cwd=HERE, check=True, stdout=stream)


def search(zig, directory):
    from paths import prepare
    zig = shutil.which(zig) or str(Path(zig).resolve())
    geom = directory / 'paths.in'
    prepare(MODE, geom)
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / ('weave.exe' if sys.platform == 'win32' else 'weave')
        run(zig, 'c++', '-O3', '-std=c++17', '-DNDEBUG', HERE/'weave.cpp', '-o', exe)
        for name, options in [
                ('first_zero', [760, 23, .25, .23, 0, .3, .26, .001, 1.25]),
                ('low_loss', [8, 28, .25, .23, 'polish', directory/'first_zero.txt', 0]),
                ('final', [9, 12, .25, .23, 'polish', directory/'low_loss.txt', .005])]:
            f = directory / (name+'.txt')
            run(exe, geom, f, *options, log=directory/(name+'.log'))
            print(name, 'matches saved schedule:', digest(f) == digest(EVIDENCE/f.name), flush=True)
    return directory/'final.txt'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='new folder, never overwrites archived results')
    parser.add_argument('--solve', action='store_true', help='run the original C++ search first')
    parser.add_argument('--zig', default='zig', help='path to zig 0.13.0')
    parser.add_argument('--full', action='store_true', help='include the additional memory-intensive 11 checks')
    args = parser.parse_args()
    dest = args.destination.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    solution = search(args.zig, dest) if args.solve else EVIDENCE/'final.txt'
    # The exported label is part of the digest, so keep the last path component stable.
    result = dest/'result'
    run(sys.executable, '-B', 'paths.py', 'export', MODE, solution, result)
    h = digest(result/'routes_l3d.json')
    print('Rebuilt SHA256', h, 'matches archive:', h == EXPECTED, flush=True)
    run(sys.executable, '-B', 'certify.py', result/'routes_l3d.json', '--out', result/'clearance.json')
    run(sys.executable, '-B', 'optics.py', result)
    run(sys.executable, '-B', 'export_check.py', result, '--require-zero', *(['--full'] if args.full else []))
    reports = [json.loads((result/f).read_text(encoding='utf-8')) for f in
               ['validation.json', 'clearance.json', 'optics.json']]
    if not all(r['geometry_sha256'] == h for r in reports) or reports[2]['events'] != 0:
        raise ValueError('geometry hash mismatch or nonzero event count')
    if not reports[0]['raw_fixed_R15_validator_pass'] or not reports[1]['clearance_pass']:
        raise ValueError('raw validator or clearance check failed')
    print('PASS', result)


if __name__ == '__main__':
    main()
