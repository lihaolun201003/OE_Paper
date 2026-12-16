"""Rebuild the portable figures offline. All input paths are relative to this file."""
from pathlib import Path
import sys,os,subprocess
sys.dont_write_bytecode=True
dir=Path(__file__).resolve().parent
for file in sorted(dir.glob('fig[1-6]_*.py'))+sorted(dir.glob('supp[1-6]_*.py')):
    subprocess.run([sys.executable,'-B',str(file)],check=True)
print('Inspect all outputs at final physical size. The optional QA script also uses PyMuPDF.')

