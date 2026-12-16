"""One-page internal decision sheet with the same source table as the article."""
from compose import *
from workbook import h2,msg
d=base('消除同层交叉，何时能降低损耗？','三维玻璃波导　/　导师讨论提纲')
p=zero(d.add_paragraph(style='09. Body First Paragraph'))
fmt(p,pre=0,post=6,together=True,keep=True,align=Align.LEFT)
p.paragraph_format.tab_stops.add_tab_stop(Pt(376),Tab.RIGHT)
put(p,'OPTICS EXPRESS     /     讨论提纲\t2026 年 12 月 16 日',font=UE,cnfont=CH,color=TEAL,bold=True,size=8.5)
p=zero(d.add_paragraph(style='01. Title'));outline(p,0)
fmt(p,pre=1,post=8,keep=True,together=True,ls=1.05,align=Align.LEFT)
put(p,'消除同层交叉，何时能降低损耗？',font=UE,cnfont=CH,color=DEEP,size=17,bold=True)
msg(d,'玻璃板模型为 150 × 150 × 1 mm³，固定 1,024 对端口，使用 20 个高度。避开交点能否降低整板平均损耗，取决于省下的交叉损耗能否抵消绕行代价。')
p=zero(d.add_paragraph(style='14. Table Caption'))
fmt(p,pre=6,post=4,keep=True,together=True,align=Align.LEFT)
put(p,'表 1　同一 v3 模型下的基模接收预测，波长 1310 nm',cnfont=CH,bold=True,color=DEEP,size=9.5)
with (P/'04_Supplementary/Data/v3_summary.csv').open(encoding='utf-8-sig') as f:
    q={r['board']:r for r in csv.DictReader(f) if r['scope']=='fund'}
rs=[['布局','同层交点','升降次数','总长 (m)','均值 (dB)','峰值 (dB)']]
for name,lab in [('variable_radius','V　变半径'),('Z8204','Z8204　早期'),('O0','O0　紧凑'),('O1','O1　均值优先'),('O2','O2　峰值优先')]:
    r=q[name]
    rs.append([lab,f"{int(r['crossings']):,}",f"{int(r['lifts']):,}",f"{float(r['total_m']):.2f}",f"{float(r['mean_db']):.6f}",f"{float(r['max_db']):.6f}"])
t=native_table(d,rs,[80,53,55,59,65,65],'lrrrrr',True,True,pad=2.3)
for i,row in enumerate(t.rows):
    for cell in row.cells:
        pp=cell.paragraphs[0];fmt(pp,pre=1.5,post=1.5,ls=1.04)
        for rr in pp.runs:paint(rr,font=UE,cnfont=CH if not i else CN,size=8.5,color=DEEP if not i else '202C32')
        if not i:
            pr=cell._tc.get_or_add_tcPr();pr.insert_element_before(el('w:shd',val='clear',fill='E9F1F2'),'w:vAlign')
msg(d,'数据见正文表 2、3。均值按 1,024 路 dB 等权计算。局部仿真加和，尚无整板实测。',small=True)
h2(d,'一　先看图 6(a)，再回到图 5(d)')
msg(d,'对照 V，Z8204 和 O0 都省下 0.0780 dB 的交叉项。Z8204 其余项多出 0.3588 dB，净增 0.2809 dB。O0 的路径合计缩短约 29 m，平均损耗降低 0.2359 dB。通道 741 的升降由 Z8204 的 16 次减为 O0 的 2 次。')
h2(d,'二　哪些结果支持方法贡献？')
msg(d,'图 2 显示同一个冲突分数可对应不同布通率。图 3 的三对实验从相同布局出发，开放相切短 S 弯后，平均交点数下降 47.68%。正文表 1 的历史 v2 对照还表明，少数小角交叉可比更多大角交叉代价更高。')
msg(d,'零同层交叉时，端口与曲率条件给出 1,618 次升降的几何下界。9,427 条候选组成的库内最优为 1,778 次，仍差 160 次。已有输入板达到该值，从空板起布的结果待核。')
h2(d,'三　请导师判断的两个问题')
msg(d,'1. 是否把论文重点放在“交叉节省与空间绕行的平衡”，把 O1、O2 的细微差距作为模型分辨能力的检验？两板均值只差 0.000060 dB，改变器件代价可使排序反转。')
msg(d,'2. 能否优先核验通道 610、614、615？O2 相对 O1 降低了最坏值，却使 614 号多损耗 0.14686 dB。宜做配对整路传播，另查写入顺序、间距与串扰。')
p=msg(d,'组内使用　｜　工作稿含 AI 生成文本。正式稿由作者依据数据独立撰写。',small=True,tip=True)
horizontal(p,'top','ABC5C6',4,4)
finish(d,P/'06_Review/导师讨论提纲.docx')

