"""Verify the GitHub Fig. 5 archive without calling the solvers."""
from pathlib import Path
import hashlib
root = Path(__file__).resolve().parent
records = (root / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines()
failures = []
for line in records:
    expected, name = line.split('  ', 1)
    path = (root / name).resolve()
    if root not in path.parents or not path.is_file():
        failures.append(name)
        continue
    digest = hashlib.sha256()
    with path.open('rb') as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        failures.append(name)
print(f'{len(records)} files checked, {len(failures)} missing or changed')
if failures:
    raise SystemExit('\n'.join(failures))

