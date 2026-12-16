from pathlib import Path
import json,csv
P=Path(__file__).resolve().parents[2]/'03_References'
links=["https://www.researchgate.net/profile/Norbert-Keil/publication/374704657_Design_and_Fabrication_of_Crossing-free_Waveguide_Routing_Networks_using_a_Multi-layer_Polymer-based_Photonic_Integration_Platform/links/65dee2c1adf2362b635a9c1d/Design-and-Fabrication-of-Crossing-Free-Waveguide-Routing-Networks-Using-a-Multi-Layer-Polymer-Based-Photonic-Integration-Platform.pdf","https://www.researchgate.net/publication/374704657_Design_and_Fabrication_of_Crossing-free_Waveguide_Routing_Networks_using_a_Multi-layer_Polymer-based_Photonic_Integration_Platform/fulltext/6a6ed664f7fdde46c0d31803/Design-and-Fabrication-of-Crossing-Free-Waveguide-Routing-Networks-Using-a-Multi-Layer-Polymer-Based-Photonic-Integration-Platform.pdf","https://www.researchgate.net/publication/374704657_Design_and_Fabrication_of_Crossing-free_Waveguide_Routing_Networks_using_a_Multi-layer_Polymer-based_Photonic_Integration_Platform/fulltext/652a89f20e4a1710e508827f/Design-and-Fabrication-of-Crossing-Free-Waveguide-Routing-Networks-Using-a-Multi-Layer-Polymer-Based-Photonic-Integration-Platform.pdf"]
def readc(k):
 with (P/k).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def wr(k,l):
 with (P/k).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=l[0].keys());w.writeheader();w.writerows(l)
p=P/'verified_references.json'
l=json.loads(p.read_text('utf8'))
r=next(t for t in l if t['id']=='Weigel2024')
c=readc('文献核验记录.csv')
z=next(t for t in c if t['引用键']=='Weigel2024')
access='期刊版全文与图注，表 I 分项经作者接收稿和期刊版相邻正文核对'
loc='pp. 1511–1517, Figs. 1–5, Sec. IV and accepted manuscript p. 5, Table I'
orig=r['access'];old=r['evidence_locator']
r['access']=z['阅读范围']=access
r['evidence_locator']=z['证据定位']=loc
r['extra_urls']=list(dict.fromkeys(r['extra_urls']+[links[0],links[2]]))
z['补充核查链接']=' | '.join(r['extra_urls'])
p.write_text(json.dumps(l,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
wr('文献核验记录.csv',c)
qq=readc('检索记录.csv')
for term in ['"Design and Fabrication of Crossing-Free Waveguide Routing Networks" filetype:pdf "Weigel" FHI','"10284924" "Crossing" Weigel JLT 1511 pdf optical link Fraunhofer TUB Berlin author Manuscript','"Design and Fabrication of Crossing-free Waveguide Routing" author site:researchgate.net table I passive routing']:
 if not any(t['检索式']==term for t in qq):
  qq.append(dict(zip(qq[0],['2026-12-16','公开网页检索','Weigel publication and accepted versions',term,'','期刊版与接收稿的范围、表 I 及相邻正文。见 Weigel2024 核验条目。'])))
wr('检索记录.csv',qq)
n=sum(x['来源']=='公开网页检索'for x in qq)
p=P/'文献调研与创新性分析.md'
s=p.read_text('utf8').replace(orig,access).replace(old,loc).replace('117 个公开网页检索式',str(n)+' 个公开网页检索式')
s=s.replace('已读网页可用正文、图注和表 I 相邻段落。表 I 的图像单元格未能逐格核验，本调研不转录其分项数值。',f'已核读作者公开的[期刊版全文]({links[0]})及图注。期刊版表 I 以图像呈现，分项由[接收稿第 5 页表 I]({links[2]})与期刊版第 IV 节交叉核查。接收稿解析中两个区间的下端末位不完整，范围以期刊版正文为准。')
s=s.replace('**读懂误差。** 图 4', '**先确定测量参考面。** 在 1550 nm，作者分开列出 4 × 1 合路器的固有 6 dB、由参考波导确定的耦合及传播合计约 2 dB，以及三级垂直器件约 2 dB 的设计仿真值。残余量同时依赖参考路径和名义器件模型。即使整机数据来自实测，也应标明分量中哪些来自仿真。此处没有采用这些分项给玻璃路径计价。\n\n**读懂误差。** 图 4')
p.write_text(s,encoding='utf8')
print('Web queries',n,len(qq))
