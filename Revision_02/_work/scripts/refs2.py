from roots import *
D=P/'03_References'
old=U/'03_References'
def clean(s):return s.replace('本地PDF相对项目根目录','项目内原文路径').replace('本地全文','原文全文').replace('本地作者预印本全文','作者预印本全文').replace('本地','项目所存')
for f in ('verified_references.json','文献核验记录.csv'):
    (D/f).write_text(clean((old/f).read_bytes().decode('utf8')),encoding='utf8',newline='')
bib=(D/'references.bib').read_text('utf-8-sig')
meta={w['id']:w for w in j(D/'verified_references.json')}
z={w['引用键']:w for w in rows(D/'文献核验记录.csv')}
matches=list(re.finditer(r'(?m)^@\w+\{([^,]+),',bib))
items={w.group(1):bib[w.start():(matches[i+1].start() if i+1<len(matches)else None)].strip()for i,w in enumerate(matches)}
assert len(items)==len(z)==len(meta)==len(matches)==36
assert set(items)==set(z)==set(meta)
assert len(set(v['doi'].lower()for v in meta.values()))==36
used=rows(D/'正文引用顺序.csv')
assert len(used)==16
for t in used:
    k=t['key'];m=meta[k]
    assert t['title']==m['title']==z[k]['题名']
    assert m['doi']==t['doi'] and m['url']==t['url']
for k,u in meta.items():
    assert u['doi'].lower() in items[k].lower() and u['doi']==z[k]['DOI']
    if u['local_source']:
        f=R/u['local_source']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==u['pdf_sha256']
assert [int(t['number'])for t in used]==list(range(1,17))
(D/'cited_references.bib').write_text('\n\n'.join(items[t['key']]for t in used)+'\n',encoding='utf8',newline='\n')
claims=[
('§1，玻璃板级光路','离子交换玻璃上的系统集成可给出板级互连背景。','工艺、输入端布置及局部测量均不同，不借用损耗系数。'),
('§1，互连需求','光子芯片内嵌数据中心互连的应用动机。','按会议摘要使用，不从中推出本端口表或板尺寸。'),
('§1，板级平面布线','Huang 等在高密度聚合物板上考虑曲线和布局，作为相关二维工作正常引用。','本稿还检查厚度内升降所占的连续曲线、空间间距及器件代价。'),
('§1，损耗目标','硅光已有面向损耗的曲线选路与目标对照。','不能声称第一次用损耗选择路径。观察的材料与候选器件不同。'),
('§1，曲线详细布线','大规模硅光布线中的层次设计、曲线和规则。','方法定位读作者稿，书目信息用正式卷期。大规模本身不足以证明方法新颖。'),
('§1，聚合物多层','垂直耦合器连接多层波导，实现无交叉的互连网络。','换层器件、分光和耦合损耗不能与本文只计板内传播的估计值并列排名。'),
('§1，双层氮化硅','两层 SiN 中介层优化并制作了 12 节点样机，可参照其从需求到实物验证的组织方式。','预印本。材料、工艺、网表与交叉计数单位不同。本文只有连续几何与数值验证。'),
('§1，硅与氮化硅','双层电路综合使用层间耦合器和分层约束，能消除层内交叉。','作者预印本。仅引用片上电路敏感性与仿真语境，不能替代玻璃实验。'),
('§1、§5.4、S8，体玻璃','在体玻璃内用相切弧匹配光程，讨论光束穿过已改性区的工艺问题。','本文条件化分析先深后浅和整路连续，文献未给出普适写入规则。'),
('§1，三维自动布线','多芯光纤扇入扇出已有三维自动路径和低损耗器件研究。','不得声称首次实现玻璃三维布线。四边接口与大规模固定关系带来不同边界条件。'),
('§4.1，实际波导弯曲','激光写入玻璃弯曲波导的模型与透射实验可相互比较。','支持采用实验检验的思路，不为第 741 路的预测损耗背书。'),
('§4.1，传播项','玻璃成分与写入方法影响损耗水平。','0.05 dB/cm 是本研究设定。该文采用不同玻璃，折算上界不能当作本板实测。'),
('§4.1、S5，标架','相对平行的法向标架提供几何定义。','只支持标架，截面姿态和标量传播近似需另核。'),
('§4.1、S5，曲率','等效直波导变换可涉及张量项，由此说明保留一阶标量修正的范围。','不能由此断言本项目一阶近似精确或给出误差上界。'),
('§4.1、S6，宽角传播','Padé 近似的宽角束传播原理。','传播角与两条波导的几何交角是不同量。文献不保证所用角度网格收敛。'),
('§5.4、S8，串扰','分层互连、跨越、层间耦合和串扰需要分别表征。','SiN-on-Si 平台的实测数据不替代本连接表的端口级耦合矩阵。')]
note=['# 文献定位与引用边界','','**Internal research draft — Not for submission**','',
'先读第 3、7、9、10 篇，再读第 4、5、6、8 篇。已有平面和多层布线都在利用几何或光学规则选路，体玻璃也已有自动布线。本文可检验的增量是把有限厚度中能否平滑出入某个高度，与平面走向、邻路所占空间和整路光学预算共同考虑，并把起布能力、完成布局和同库光学选择分别验证。','',
'## 以一个器件问题组织方法与验证','',
'[Xia 等的预印本](https://arxiv.org/abs/2604.12566)先给互连任务，随后将双层器件设计、路径配置与通道测试放在同一问题中。第二版只借用这一论证次序。双层氮化硅样机能用实物测试回答的问题，在这里需要分为三步。先验收固定端口与完整中心线，再用共同的 1310 nm 模型比较实际布局，最后固定候选集与升降上限，看预测损耗能否改变路径选择。第 610 路负责展示决策，第 421 路展示参数敏感性。本文没有加工数据。','',
'[Huang 等](https://doi.org/10.1109/OECC48412.2020.9273659)的板级平面工作支持弯曲半径与布局的背景。[Ling 等](https://doi.org/10.1364/OFC.2021.Th1A.37)和 [Charles 等](https://doi.org/10.1364/AO.51.006489)表明三维自动布线、相切圆弧和光程控制均有先例。本文的定位应具体到固定四边连接、平滑升降的实际占地和同条件的损耗选择。不同网络和材料之间均未做损耗优劣排序。','',
'## 正文 16 条引文','',
'中英文采用同一顺序，补充材料沿用主稿编号。每条题名链接到 DOI 或预印本。编号与[文中位置表](正文引用顺序.csv)和[引用子集](cited_references.bib)一致。','',
'| 号 | 文献与定位 | 使用位置 | 支持的表述 | 适用边界 |','|---:|---|---|---|---|']
records=[]
for t,(loc,use,limit)in zip(used,claims):
    k=t['key'];r=z[k]
    url=t['url']
    if k=='Xia2026':url='https://arxiv.org/abs/2604.12566'
    if k=='ZhouPHORGE2026':url='https://arxiv.org/abs/2612.19748'
    link='['+t['title']+']('+url+')'
    note.append('| '+' | '.join([t['number'],link+'。'+r['证据定位'],loc,use,limit])+' |')
    records.append([t['number'],k,t['doi'],url,r['证据定位'],loc,use,limit])
note+=['','## 核验范围','',
'2026 年 12 月 16 日沿用已核的 [36 项书目](references.bib)、[证据定位及题录](文献核验记录.csv)、[原检索记录](检索记录.csv)与 [Crossref 候选表](Crossref检索候选.csv)。候选表用于发现文献，不是正文引文。[第二版引用用途](第二版引文核对.csv)列出本次采用的全部条目。逐条比对 BibTeX 键、DOI 与元数据表，复查项目内九份原文指纹。16 项在正文题录、顺序表与书目中逐项对应，含两项明确标记的预印本。','',
'第二次重点核读板级平面及硅光布线、双层原型与体玻璃器件的原文或出版记录。其余物理和数值条目以已核全文、作者稿或书目中注明的有限范围为据。会议摘要、作者稿和正式出版版本分开注明。第 5 篇采用 2026 年正式卷期，第 6 篇采用 2024 年卷期。第 7、8 篇按检查时的预印本状态处理。正式写作前再核对出版状态、引用权限与作者自己的文献理解。']
(D/'文献定位说明.md').write_text('\n'.join(note)+'\n',encoding='utf8',newline='\n')
with (D/'第二版引文核对.csv').open('w',encoding='utf-8-sig',newline='')as f:
    writer=csv.writer(f);writer.writerow(['编号','键','DOI','原文','定位','使用位置','依据','边界']);writer.writerows(records)
print('PASS',len(meta),'metadata checked',len(used),'cited',sum(bool(m['local_source'])for m in meta.values()),'source document hashes matched')

