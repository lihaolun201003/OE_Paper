from pathlib import Path
L=Path(__file__).resolve().parent
c=L/'claims2.py'
if 'Condrat2014' not in c.read_text('utf8'):
 with c.open('a',encoding='utf8') as f:f.write("""
add('Condrat2014','图约束轨道分配、交点下界、平面布线',
'Crossing-aware planar channel routers have used both sorting and graph-constrained track assignment to minimize crossings while controlling bends.',
'公开作者稿相关章节，核对正式卷期','Author manuscript, Sections I.A–B, track-assignment algorithm and evaluation',
'作者稿标题前有会内编号。单平面轨道图的约束对象及其最小交叉证明不直接覆盖本项目的高度及曲率条件。',['https://my.ece.utah.edu/~kalla/papers/TCAD2014-optical-interconnects-kalla.pdf'])
add('Xia2025','相关作者较早的 ECOC 会议工作',
'An earlier conference report described a fabricated multilayer silicon nitride waveguide interposer for chiplet connectivity.',
'作者机构摘要','University of Hong Kong repository, ECOC 2025 abstract',
'该报告与 2026 预印本的作者名单和题名均不同。不可将预印本中的模型与实测细节转引为该会议正式结果。',['https://hub.hku.hk/handle/10722/370771','https://dblp.org/rec/conf/ecoc/XiaHLWLLFX25.html'])
add('Minz2006','早期三维系统级封装与光电混合路由',
'Optical routing for three-dimensional system-on-package designs has addressed the assignment of nets to optical and electrical resources.',
PAPER,'DATE 2006, problem formulation and routing phases, pp. 1–2',
'三维系统封装中的光电资源分配。以原文首页核实 Jacob R. Minz、Somaskanda Thyagaraja 和 Sung Kyu Lim。与 2007 年相似题名的扩展稿分开。',[pdfs['Minz2006']])
""")
p=L/'build.py';s=p.read_text('utf8')
if 'Condrat2014' not in s:
 s=s.replace('D={**base,**extra,**software}',"D={**base,**extra,**software,'Condrat2014':'10.1109/TCAD.2014.2317575','Xia2025':'10.1109/ECOC66593.2025.11263305'}")
 s=s.replace(" pub=d['resource']['primary']['URL'].replace",''' if key=='Minz2006':
  parts=[dict(given='Jacob R.',family='Minz'),dict(given='Somaskanda',family='Thyagaraja'),dict(given='Sung Kyu',family='Lim')]
  authors=[natural(x) for x in parts]
  assert all(n in (L/'Minz2006.txt').read_text('utf8')[:160] for n in authors)
 pub=d['resource']['primary']['URL'].replace''')
 s=s.replace("'Condrat2012','Arriola2013')","'Condrat2012','Arriola2013','Condrat2014','Minz2006')")
 p.write_text(s,'utf8')
from build import write
write()

