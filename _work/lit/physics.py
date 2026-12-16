from pathlib import Path
L=Path(__file__).resolve().parent
c=L/'claims2.py'
if 'Shyroki2008' not in c.read_text('utf8'):
 with c.open('a',encoding='utf8') as f:f.write("""
add('Shyroki2008','三维曲线坐标的 Maxwell 变换、标量近似边界',
'An exact straight-guide representation of a bent or twisted waveguide generally requires transformed permittivity and permeability tensors.',
'DTU 公开出版版全文','pp. 414–419, Eq. (1), Sections II–V and Eq. (14)',
'精确变换涉及张量与矢量项。项目采用沿平行移动标架的一阶弱导标量折射率梯度，文献无法为项目具体系数、弯曲和扭转给出误差界。',['https://backend.orbit.dtu.dk/ws/portalfiles/portal/3801367/Shyroki.pdf','https://orbit.dtu.dk/en/publications/exact-equivalent-straight-waveguide-model-for-bent-and-twisted-wa/'])
add('Hadley1992','宽角波束传播、Padé 逼近、前向直通损耗',
'Padé approximants improve the angular accuracy of the forward scalar Helmholtz propagator relative to the paraxial approximation.',
'公开作者稿网页全文及出版社摘要','pp. 1426–1428, Eqs. (1)–(6), Table 1 and Figs. 1–3',
'文中的平面波传播倾角与波导几何交角属于不同物理量。方法支持宽角近似的原理，不能据此认定特定网格收敛、实现为 Direct、所有交叉均无误差或取得全端口散射。',['https://www.researchgate.net/publication/26864570_Wide-angle_beam_propagation_using_Pade_approximant_operators','https://opg.optica.org/ol/abstract.cfm?uri=ol-17-20-1426'])
""")
p=L/'build.py';s=p.read_text('utf8')
if 'Shyroki2008' not in s:
 s=s.replace('D={**base,**extra,**software,',"D={**base,**extra,**software,'Shyroki2008':'10.1109/TMTT.2007.914637','Hadley1992':'10.1364/OL.17.001426',")
 s=s.replace("LOC=list(j('local.json').items())","PM.update({x['doi'].lower():x for x in j('pubmed/hadley.json')['resultList']['result']})\nLOC=list(j('local.json').items())")
 s=s.replace("'Condrat2014','Minz2006')","'Condrat2014','Minz2006','Shyroki2008')")
 p.write_text(s,'utf8')
from build import write
write()

