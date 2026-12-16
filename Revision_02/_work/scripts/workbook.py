"""Author discussion workbook, including editable original-writing fields."""
from compose import *
from itertools import count
from docx.enum.text import WD_LINE_SPACING
import csv
serial=count(70001)
def ctrl(d,tag,alias,placeholder,style='09. Body First Paragraph',work=True,minimum=0):
    """Rich text control containing only a replaceable prompt, never article prose."""
    p=d.add_paragraph(style=style)
    if work:
        zero(p);fmt(p,pre=3,post=7,keep=False,together=False,ls=1.15,align=Align.LEFT)
        horizontal(p,'bottom','A9BEC3',4,4)
        put(p,placeholder,font=UE,cnfont=CH,size=9,color='536D79')
        if minimum:
            p.paragraph_format.line_spacing=Pt(minimum)
            p.paragraph_format.line_spacing_rule=WD_LINE_SPACING.AT_LEAST
    else:
        fmt(p,post=6,keep=False,together=False)
        put(p,placeholder)
    outer=el('w:sdt');pr=el('w:sdtPr');content=el('w:sdtContent')
    pr.append(el('w:alias',val=alias));pr.append(el('w:tag',val=tag))
    pr.append(el('w:id',val=next(serial)));pr.append(el('w:showingPlcHdr'));pr.append(el('w:richText'))
    outer.append(pr);outer.append(content)
    p._p.addprevious(outer);content.append(p._p)
    return p
def h1(d,num,title):
    p=zero(d.add_paragraph(style='01. Title'))
    fmt(p,pre=0,post=8,keep=True,together=True,ls=1.06,align=Align.LEFT)
    if num>1:p.paragraph_format.page_break_before=True
    outline(p,0)
    put(p,'0'+str(num)+'    ',font=UE,color=TEAL,size=13,bold=True)
    put(p,title,font=UE,cnfont=CH,color=DEEP,size=15,bold=True)
def h2(d,t):
    p=zero(d.add_paragraph(style='08. Section Header 2'));outline(p,1)
    fmt(p,pre=10,post=3,keep=True,together=True,ls=1.08,align=Align.LEFT)
    put(p,t,italic=False,bold=True,font=UE,cnfont=CH,color=DEEP,size=10)
    return p
def msg(d,t,small=False,tip=False):
    p=zero(d.add_paragraph(style='09. Body First Paragraph'))
    fmt(p,pre=2,post=4,together=True,keep=False,ls=1.23,align=Align.LEFT)
    opt(p._p.get_or_add_pPr(),'w:autoSpaceDE',val='0')
    put(p,t,font=UE,cnfont=CH if (tip or small) else CN,color=TEAL if tip else GREY if small else '202C32',size=8.5 if small else 10)
    return p
def q(d,k,label,prompt,empty='[在此用英文独立起草]',space=20):
    h2(d,label);msg(d,prompt)
    ctrl(d,k,label,empty,minimum=space)
def wt(d,k,t,headers,rows,widths,align,pad=3):
    p=zero(d.add_paragraph(style='14. Table Caption'))
    fmt(p,pre=6,post=5,keep=True,together=True,align=Align.LEFT)
    put(p,f'表 {k}　'+t,cnfont=CH,bold=True,color=DEEP,size=9.5)
    tb=native_table(d,[headers]+rows,widths,align,True,True,pad=pad)
    for i,r in enumerate(tb.rows):
        for j,c in enumerate(r.cells):
            pp=c.paragraphs[0];fmt(pp,pre=2,ls=1.08)
            for rr in pp.runs:
                paint(rr,font=UE,cnfont=CH if i==0 else CN,size=8.5 if i else 8.5,color=DEEP if i==0 else '202C32')
            if i==0:
                pr=c._tc.get_or_add_tcPr();fill=el('w:shd',val='clear',fill='E9F1F2');pr.insert_element_before(fill,'w:vAlign')
    return tb
d=base('作者工作簿 | 面向高密度玻璃光互连的三维布线','三维光波导布线　　作者工作簿　　第二版')
h1(d,1,'一条波导怎样穿过一千多条固定连接')
msg(d,'研究故事　　面向高密度玻璃光互连的损耗感知三维光波导自动布线',True,True)
source=(P/'06_Review/一页研究故事.md').read_text('utf-8-sig')
for x in source.splitlines():
    if not x.startswith('**')or 'Internal research draft' in x:continue
    _,lead,txt=x.split('**')
    p=zero(d.add_paragraph(style='09. Body First Paragraph'))
    fmt(p,pre=4,post=4,together=True,ls=1.15,align=Align.LEFT)
    opt(p._p.get_or_add_pPr(),'w:autoSpaceDE',val='0')
    put(p,lead.strip('。')+'　',font=UE,cnfont=CH,color=DEEP,size=10,bold=True)
    put(p,txt,font=TNR,cnfont=CN,color='202932',size=10.5)
h2(d,'第一次读图，先沿第 741 路走一遍')
msg(d,'图 1 找两端，图 2 看落点与转弯，图 3 看斜线上下的邻线。图 4 看第 610 路为何多用一次升降。',False,True)
h1(d,2,'组会口述稿')
msg(d,'约三分钟　　数字按口语简化。可一边指图，一边讲第 741 路。',True,True)
talk=[
('开场　约 30 秒','老师好，我这项工作想解决的问题是，在一块只有一毫米厚的玻璃板里，怎样自动接通一千零二十四对固定端口，同时控制光损耗。我们有二十个可用高度，可波导不能急转弯。拿十五毫米的弯曲半径来说，只升高五十微米，就要占掉一点七三毫米的水平距离，降回来还得再留一段。'),
('图 1、图 2　约 40 秒','我先让程序把每条线从端口往里引，算出升降后能落在哪里，再用直线和圆弧接起来。这次实验起初没有铺好任何三维曲线，但事先给了三百六十八条返回线的分组和高度。第一遍有三条没接通。程序把它们两端的引线加长，换了布线顺序，增加搜索预算，再布一次就全部接通了。这次允许交叉。'),
('图 3　约 45 秒','如果希望把同层交叉也消掉，就得看另一组利用已有路径的实验。请看第七百四十一路。沿着板边的方向走，它在初代布局里要上下十六次。紧凑布局让它斜着穿过板子，整条线只升降两次。中间这段直线有一百一十七毫米长。如果邻线不动，另外十九个高度每个都有地方挡着它。可见，哪条路能走得通，取决于方向、高度和转弯位置怎么配合。'),
('图 4　约 45 秒','再看光学代价。用同一个模型计算，初代布局虽然消除了同层交叉，平均损耗却比参考布局高。紧凑布局的平均基模损耗从参考的约一点零四降到零点八零分贝。约六成收益来自少走路。在同一批候选里，把整板升降上限固定为一千七百七十八次，按最差通道损耗重新选路，名义峰值从一点四三降到一点三九分贝。第六百一十路多用了一次升降，却因为每次跨越的高度不同，合计损耗更低。不过，换一组器件参数，峰值优势可能消失。'),
('收尾　约 20 秒','所以我的结论是，要把走向和高度放在一起安排。手中有不同走法时，可以用光学代价来选。现在有证据的是给定分组后的自动构造，以及历史路径中的损耗选路。还要补上仅给端口表的独立记录，并对决定峰值的两条候选做整路验证。')]
for h,t in talk:
    h2(d,h);msg(d,t)
print('spoken characters',sum(len(re.findall('[一-龥]',b))for a,b in talk))
h1(d,3,'导师追问时，回到图与证据')
msg(d,'把每句结论与它需要的前提放在一起。表中页码与第二版中英文主稿相同。',True,True)
wt(d,1,'一句话能说到哪里',['导师可能追问','可以回答的范围','先翻哪里'],[
['空板能不能布通','给定 368 条返回线的分组和高度，没有预铺曲线。本次从 1,021 路修复到 1,024 路。','第 3、4、6 页\n表 1、补充 S1'],
['为什么不直接多加几层','高度间隔与升降占地不同。图中 50 µm 变高需要约 1.73 mm 的水平距离。','第 2 页\n图 1、式（1）'],
['哪次确实改了原线','第 741 路在一份历史板内合并下降，整板少一次升降。三套历史布局则来自不同搜索。','第 4、5 页\n图 2、补充 S3'],
['1,778 是全局最优吗','几何下界 1,618。1,778 在给定 9,427 条候选内最优，仍差 160 次。','第 7 页\n图 3、补充 S4'],
['损耗真的决定过选路吗','同库、相同升降上限，先优化最差通道，再优化总和。第 610 路给出可复核的决策。','第 8、9 页\n图 4、补充 S7'],
['能否据此断言可加工','还需检查间距裕量、整路传播、加工顺序和串扰。两处相反的深浅关系足以提醒我们。','第 9 页\n补充 S6、S8']],[94,203,80],'lll',2.2)
h2(d,'白板推导　为什么改走向能省得更多')
msg(d,'三种布局的端口表相同。相对参考布局，紧凑布局平均每路缩短 28.32 mm，换成 2.832 cm，乘以假定的 0.05 dB/cm，约为 0.142 dB。再加上交叉项 0.078 dB、弯曲与升降的净变化 0.016 dB，合计约 0.236 dB。分量须从未舍入数据计算。')
h2(d,'讨论笔记')
ctrl(d,'wb_meeting','讨论笔记','[记下导师最关心的一项工程约束，以及用哪份记录回答。]',minimum=27)
h1(d,4,'把证据写成自己的论证')
msg(d,'先关掉两篇研究稿，打开四张图和两张表。下方是可直接输入的 Word 编辑框。先写自己的意思，再决定英文措辞。',True,True)
q(d,'wb_problem','需求和边界','为什么不能交换端口？即使有 20 个可用高度，为什么仍不能每遇到一个交点就跨过去？','[用自己的话给出研究问题与一个定量例子。]',28)
q(d,'wb_method','方法的关键选择','沿第 741 路解释端口引入、目标高度和中间走向怎样相互限制。把给定分组构造与调用历史路径的输入分别写清。','[用自己的英文写一段方法，不先列算法名。]',30)
q(d,'wb_comp','说清比较条件','写清三套布局的共同条件和不同起点。解释哪一种比较能说明选路目标的作用，哪一种只能说明布局差异。','[写一段结果，写出比较对象与适用范围。]',30)
q(d,'wb_loss','光学决策','说明为什么第 610 路多一次升降也可能更好。解释在 22 组设置下重算后，峰值结论受到什么限制。','[写一段光学解释，区分名义预测与实测。]',30)
q(d,'wb_abstract','最后写摘要','用五句话依次表达工程困难、关键决策、构造能力、共同模型中的损耗和验证边界。不要把独立实验写成一次运行。','[粘贴你本人独立写作的英文摘要。]',30)
h1(d,5,'下一轮先核查什么')
msg(d,'优先核对会改变论文主张的证据。未确定的事项保留空白。',True,True)
h2(d,'最高优先级　原始端口表起布')
msg(d,'需要逐个种子绑定端口表、启动命令、分组与冻结条件、初始占用、最终曲线及验收记录。仅有中间日志中的 2,040 或 1,995，不能给主实验和先导实验补值。')
ctrl(d,'wb_ports','端口表起布记录','[记录是否存在另存的五次主实验、五次对照和先导文件。]',minimum=26)
h2(d,'第二优先级　核对哪条路径决定峰值')
msg(d,'在相同入射、接收、网格和边界下比较第 610 路的两种走法，再看芯宽增加时第 421 路为何成为瓶颈。约 0.033 dB 的峰值优势只属于名义模型。')
ctrl(d,'wb_transfer','整路验证','[记录两路的候选编号与所缺的整路证据。]',minimum=26)
h2(d,'署名与数据责任')
for k,h,z in [('authors','署名与单位','[作者姓名、排序、单位、贡献、通讯作者及邮箱]'),('funding','经费与致谢','[资助来源、项目编号和需要致谢的支持]'),('disclosures','利益披露','[由每位作者确认利益披露情况]'),('availability','数据许可','[连接表、路线、仿真数据与脚本各自的分享权限]')]:
    ctrl(d,'wb_'+k,h,z,minimum=20)
h2(d,'使用边界')
msg(d,'这份工作簿和两份研究稿由 OpenAI Codex（GPT-6，OpenAI，2026 年 12 月 16 日）生成，供本人理解、组会讨论和复核。对正式稿，只在作者独立完成的文字上做编辑。代码和图件使用记录、期刊政策入口及需核查的问题见 05_Research_Audit。',True)
finish(d,P/'01_Manuscript/OE_Author_Workbook.docx')

