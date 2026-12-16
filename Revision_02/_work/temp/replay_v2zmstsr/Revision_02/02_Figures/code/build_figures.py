"""Render all nine figures from the supplied exhibits, then inspect all output formats.
Run in a working copy. Replaces the generated PDF, PNG and SVG files in 02_Figures.
No network, field solver or route optimizer is used.
"""
from pathlib import Path
import sys,subprocess,os
if not __debug__:raise SystemExit("Please run without -O.")
code=Path(__file__).resolve().parent
os.environ['PYTHONUTF8']='1'
os.environ['MPLCONFIGDIR']=str(code.parents[1]/'_work'/'mpl')
os.environ['PYTHONDONTWRITEBYTECODE']='1'
for script in ('fig1_space','fig2_construction','fig3_layouts','fig4_loss',
               'supp1_shortS','supp2_bounds','supp3_components','supp4_numerics','supp5_order','check_figures'):
    subprocess.run([sys.executable,'-B',str(code/(script+'.py'))],cwd=code,check=True)
print('PASS. 9 figures each in PDF, SVG and PNG. See figure_preflight.csv.')
