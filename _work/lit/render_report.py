from pathlib import Path
from build import R,L,canonical
import re,json
records=json.loads((R/'verified_references.json').read_text('utf8'))
refs={x['id']:x for x in records}
sections=[(L/f'report_{i}.md').read_text('utf8').strip() for i in range(1,5)]
s='\n\n'.join(sections)+'\n'
s=s.replace('本项目提供了一组罕见的同一端口映射对照','本项目可以用同一端口映射做两组对照').replace('1.503 是本项目的梯度乘子，不是 Shyroki 给出的普适常数','1.503 是本项目选取的梯度乘子，引用 Shyroki 时仅用其说明模型层级和近似条件').replace('## 附表、逐项阅读索引','## 附表　逐项阅读索引').replace('用两三段界定一个尚需回答的设计判断。对长距离、弱导和固定映射的约束，减少交叉所换来的空间弯曲成本能否被抵消。','引言可用两三段引出具体判断。在长距离、弱导和固定映射的约束下，减少交叉所节省的直通损耗能否抵消空间弯曲成本？').replace('以一个固定的 1024 路板级实例为对象','在一个固定的 1024 路板级实例上').replace('**能够支持的贡献**是在一个','**能够支持的贡献**是在一个').replace('nₑq','n_eq')
def cite(m):
 key=m.group(1)
 return '['+m.group(2)+']('+refs[key]['url']+')'
s=re.sub(r'\[\[([A-Za-z0-9]+)\|(.+?)\]\]',cite,s)
assert '[[' not in s
groups={
 '器件平台、工艺和板级互连':'Brusberg2025 Castro2025 Huang2020 Charles2012 Ling2021 Yu2026 Yoo2016 Dangel2015 Mirshafiei2016 Xiao2025 Thomson2007 Fernandez2025 Kim2026',
 '交叉、多层、弯曲和光学对照':'Weigel2024 Xia2025 Xia2026 Suzuki2026 Arriola2013 Vogelbacher2019 Ishigure2015 Sacher2017 Shang2015 Baghsiahi2014',
 '设计自动化和数值方法':'Minz2006 Condrat2012 Condrat2014 Deng2025 Zhou2026 ZhouPHORGE2026 Wu2025 Kirkpatrick1983 Virtanen2020 Huangfu2018 Bishop1975 Shyroki2008 Hadley1992'
}
ks=[k for keys in groups.values() for k in keys.split()]
assert len(set(ks))==len(ks)==len(refs) and set(ks)==set(refs)
for group,keys in groups.items():
 s+='\n### '+group+'\n\n| 引用键 | 证据范围 | 核查位置 |\n|---|---|---|\n'
 for key in keys.split():
  x=refs[key];s+=f"| [{key}]({x['url']}) | {x['access']} | {x['evidence_locator']} |\n"
assert not re.search(r'(turn\d+\w+|||\[\[|TODO|\\\\Users)',s)
for link in re.findall(r'\]\(([^)\n]+)\)',s):
 if not link.startswith('https://'):assert (R/link).exists(),link
assert len({x['url'] for x in refs.values() if x['url'] in s})==len(refs)
(R/'文献调研与创新性分析.md').write_text(s,'utf8')
print('characters',len(s),'han',len(re.findall('[\u4e00-\u9fff]',s)), 'links',s.count(']('))

