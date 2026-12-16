from pathlib import Path
import os,sys,json,csv,gzip,re,hashlib,collections
from collections import Counter
P=Path(__file__).resolve().parents[2]
U=P.parent
R=U.parent
W=P/'_work'
V=Path.home()/'.codex/worktrees/sp3d/1217-report-materials/experiments/RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024'
C=R/'OpticalWaveguideRouter2D/experiments/COLD_START_20_HEIGHT_1024'
A=C.parent/'20H_G4_MULTI_ARC_ABLATION_FINAL_1024'
Z=R/'experiments/zero_crossing_1024'
H=R/'experiments/optimize_1024'
B=R/'1217-report-materials/experiments/variable_bend_radius_1024'
L=R/'LOSS_AWARE_NATIVE_3D_ROUTING_1024'
M=V/'11_loss_aware_milp'
def j(p):
    with open(p,encoding='utf-8-sig') as f:return json.load(f)
def rows(p):
    with (gzip.open if str(p).endswith('gz') else open)(p,'rt',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
F=C.parent.parent/'four_side_1024'/'fanout1024'
I=C/'03_fanout_and_xy/run_initial_20h'
N=C/'04_initial_3d_and_e5_repair/nonc4_programme'
D=R/'experiments/direct_8204'
Y=P/'02_Figures'
S=P/'04_Supplementary'
Q=P/'05_Research_Audit'
def show(p,lines=None,rg=None):
 t=p.read_text(encoding='utf8-sig' if False else 'utf-8-sig').splitlines();print('---',p.name);print('\n'.join(str(i)+':'+a[:290] for i,a in enumerate(t,1) if (not lines or any(i>=k and i<=l for k,l in lines)) and (not rg or re.search(rg,a,re.I))))
E=R/'experiments/elegant_3d_1024'
T=R/'experiments/ten_ideas_1024'

