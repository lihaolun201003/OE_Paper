"""Author-owned empty writing controls, evidence exercises and a separate unfilled article shell."""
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
    put(p,f'练习表 {k}　'+t,cnfont=CH,bold=True,color=DEEP,size=9.5)
    tb=native_table(d,[headers]+rows,widths,align,True,True,pad=pad)
    for i,r in enumerate(tb.rows):
        for j,c in enumerate(r.cells):
            pp=c.paragraphs[0];fmt(pp,pre=2,ls=1.08)
            for rr in pp.runs:
                paint(rr,font=UE,cnfont=CH if i==0 else CN,size=8.5 if i else 8.5,color=DEEP if i==0 else '202C32')
            if i==0:
                pr=c._tc.get_or_add_tcPr();fill=el('w:shd',val='clear',fill='E9F1F2');pr.insert_element_before(fill,'w:vAlign')
    return tb
def wb():
    d=base('作者独立写作工作簿 | 三维玻璃光波导','作者工作簿　/　独立写作与数据核查')
    h1(d,1,'作者独立写作工作簿')
    msg(d,'从图和原始记录开始写。先用自己的话回答问题，再给导师看证据和你写的英文。',tip=True)
    msg(d,'请先另存副本。点击灰蓝色方括号即可输入，内容会自动向下延伸。每页的字母与数字对应《实验数据来源核对表》里的 ID。正文和补充材料的中英文讨论稿均含 AI 生成文字，不能直接用作投稿文本。')
    wt(d,1,'先完成一组可核验的比较',['写作顺序','先看什么','这一轮要留下什么'],[
        ['结果','图 5、图 6、表 2','同一接收口径下，三个布局的差值和原因。'],
        ['对照','图 2、图 3、表 1','每个开关究竟改变了什么，哪些变量没有锁定。'],
        ['方法','图 1、图 4、补充材料','一位同学照着原始文件能复算的步骤和假设。'],
        ['引言与摘要','三篇重点文献及其原图','前人已经完成的工作，本研究可以新增的判断。']
    ],[59,106,212],'lll')
    q(d,'question','先写科学问题','如果导师只允许保留一个比较，你会选择哪几块板？若长度和交叉项恰好抵消，哪个器件项会改变你的选择？','[我的问题和可推翻它的观察]',26)
    q(d,'scope','限定研究对象','写下固定的端口配对、允许的路径、波长、接收端和判断优劣的量。再写一句主动放弃的外推。','[研究对象、评价指标和适用边界]',26)
    h2(d,'保留本人写作记录')
    ctrl(d,'author-log','本人写作记录','[姓名、日期、当前文件版本、核过的源文件 ID]',minimum=23)
    msg(d,'完成练习后，另用同目录的 OE_Author_Starter.docx 组织本人英文原稿。若用工具校对语言，保存校对前的原文、变更和作者确认记录。',small=True)
    h1(d,2,'先写结果，解释损耗排序')
    msg(d,'打开表 2，再用 Optics/data/v3_boards.csv 和 Data/common_attenuation.csv 复算。先核对波长、传播系数与接收端。',tip=True)
    wt(d,2,'统一 v3 基模口径，均值单位为 dB',['布局','同层交点','升降数','总长 (m)','均值','相对 V 的变化'],[
        ['V','1,266','1,950','155.05','1.039970','基准'],
        ['Z8204','0','8,204','157.46','1.320832','[算差值]'],
        ['O0','0','1,778','126.06','0.804113','[算差值]'],
        ['O2','0','1,778','126.16','0.795522','[算差值]']
    ],[51,61,52,61,67,85],'lrrrrr')
    msg(d,'出处为 B05、B08、B11–B14、V01–V04。正文 V 在光学数据表中也记为 VR 或 variable_radius，O0 与 Z1778 为同一几何。',small=True)
    q(d,'sign','比较一　为什么两块零同层交叉板落在基准两侧','分开计算省掉的交叉项、普通升降、完整空间器件、平面弯和传播项。哪个量随总长同比变化？每个物理交点为什么要计两个臂？',space=27)
    q(d,'break-even','比较二　改变一个假设后，结论还成立吗','固定其他器件计价。V 的平均每臂交叉损耗要达到多少，Z8204 才与 V 持平？将交叉代价置零，O0 的优势还在吗？说明这个计算没有覆盖的物理效应。',space=27)
    q(d,'tail','比较三　平均损耗、透射率和最差通道','用通道损耗逐路换算线性功率，再取平均。比较 O2 和 O0 的均值、P95、P99 与峰值。解释为什么不能把峰值降低写成所有通道受益。',space=27)
    msg(d,'自查时看图 6(d)。22 种指定模型设定没有统计权重，不能写成 50% 的失效概率。',small=True)
    h1(d,3,'写清楚对照能支持的归因')
    msg(d,'依次查看 T01–T12、G02、G13、G19、G20 和 L01–L09。把每项结果分成输入、允许的变化、验收、输出四步。',tip=True)
    wt(d,3,'把实验放回各自的起点',['对照','应当相同','需要主动交代的差别'],[
        ['按族与退火','端口和方向族的高度预算','最优种子筛选，另有两组没有布通。'],
        ['相切短 S 弯','4,548 交点起点与种子','两个分支的实际评估批次略有差异。'],
        ['可变半径','G4 起点、引出端与种子','固定半径也继续搜索，三维修复会改变结果。'],
        ['倾斜转弯','同一块 2,200 板和窗口','控制、指定目标与开放搜索分别计数。'],
        ['V 对 LA','固定配对与旧 v2 计价','角度分布与邻路代价一起改变。']
    ],[74,122,181],'lll')
    q(d,'graph','从图 2 解释代理目标','四个种子为什么能有相同族内图分数，却得到不同的实际交点数和布通率？说明什么条件下图边可以代表不可避免的平面冲突。',space=21)
    q(d,'s-bends','从图 3 写一段配对消融','先明确被关掉的是哪一类弯，再报告三对差值。说明 47.68% 使用哪个分母，900 秒辅助臂是否能并入主实验。',space=21)
    q(d,'inclined','把倾斜动作的贡献从整板重排中分离','以同一批窗口回答转弯过程中改变高度节省了多少次升降。补入 11 对光学对照的正反两类结果，并解释为什么不能把全部改善归给这项动作。',space=21)
    msg(d,'V 至 LA 另用旧模型讨论。回到补图 S2，看每臂均值降低到什么程度才能抵消交点增加。',small=True)
    h1(d,4,'让方法可以被复算')
    msg(d,'先画清各实验分支，再写方法。请用原始代码核实调用关系。不同起点的实验共享输入约束，不能合写成一次自动运行。',tip=True)
    q(d,'ports','端口和几何量　P01–P05、G05–G09','写出端点位置与法向、20 个平台、板边界、中心线最小间距和弯曲半径。解释同一对路径的多个交点如何计数，以及一次跨多层升降如何计数。',space=24)
    q(d,'choice','不同阶段需要什么搜索变量　G01、G10–G20','分别描述族内分配、局部几何替换、投影上的高度安排和完整路径选择。哪一种接受暂时变差的解？哪个阶段需要回退整个邻域？',space=24)
    q(d,'bounds','证明适用于哪个可行集合　G14–G17','不用照抄推导，自己从端点交替、角部曲率排斥和离开后必须返回这三步重建 1,618。再解释 1,778 的下界证书为什么需要一个已验证的可行解。',space=24)
    q(d,'optics','光学预算的计算单位　F01–F19、V01、V02','写清楚入射、参考直波导、接收模式、完整器件内部的相位和器件间丢失的相位。哪一项由长度相乘，哪些项逐器件相加？何时路径代价可以预先固定？',space=24)
    q(d,'verify','收敛与物理验证　F08、F12、F13、V13–V17','检查一次加密是否同时改变了横向、纵向步长和窗口。用 118 号整路偏差说明能否把局部网格区间当成全板误差条。',space=24)
    msg(d,'方法应让他人能重建一个关键图点。请记录源文件 ID、行键、量纲和计算过程。',small=True)
    h1(d,5,'用原始文献建立研究位置')
    msg(d,'把每篇先例对应到一条可核实的句子。阅读原文中的装置、图表和方法限制，再决定是否引用。下表的键可直接在 references.bib 中检索。',tip=True)
    wt(d,4,'先例能排除哪些过强的主张',['文献键','核对对象','你要说明的可比条件'],[
        ['Huang2020','板级二维聚合物自动布局','通道数、弯曲半径及平面可行性。'],
        ['Weigel2024','四层聚合物网络','垂直耦合器与连续升降的几何代价。'],
        ['Xia2026','氮化硅中介层预印本','层间转接、损耗分配和实测范围。'],
        ['Brusberg2025','千路离子交换玻璃布局','端口拓扑、端接位置及加工方法。'],
        ['Yoo2016','三维直写阵列','线阵到面阵与四边固定配对的差别。']
    ],[84,117,176],'lll')
    q(d,'prior','引言第一步　别人解决了什么','选两篇最接近的论文。给出可供导师查阅的页码或图号。若只读到摘要，限于摘要明确写出的内容。','[文献键、页码或图号、作者自己的概述]',23)
    q(d,'gap','引言第二步　哪一步还缺证据','把规模、零交叉、优化工具这些已有先例先放到一边。只用一个问题解释为什么要同时看垂直运动、长度和光学分项。',space=23)
    q(d,'abstract','最后再写标题和摘要','写下对象和约束、判断方法、关键对照与限制。控制在 100 个英文词以内，不引文献。删除没有对照支持的优先权表述和未实测的器件指标。','[我拟定的英文标题及摘要]',32)
    msg(d,'需要核对的论文保留出处。正式文献编号跟随你自己原稿中的首次引用顺序。',small=True)
    h1(d,6,'和导师确认哪些证据还缺')
    msg(d,'以下各栏均待本人和合作者确认。请保留原始版本，记录决策日期、证据文件或同意方式。',tip=True)
    q(d,'model-limit','确定当前主张的强度','若只保留几何证书和数值预测，哪些话需要删去？若要声称峰值改善，优先验证哪两条通道、哪两个版本？异高耦合和串扰还缺什么？','[可保留的主张、所缺数据及负责人]',20)
    q(d,'thesis','确认前期公开、许可和作者顺序','记录毕业论文正式题名、年份、存档和公开方式、图件权利、与本研究的重叠和新增工作。列出作者、单位、贡献、通信邮箱及确认状态。','[书目信息、权利依据和署名确认]',20)
    q(d,'declarations','逐项核实文末声明','由作者本人确认资助项目和编号、致谢、各自利益关系、数据可见范围与真实持久链接。缺少证据的空板实验继续保留为待核。','[声明依据、共享许可和数据访问条件]',20)
    q(d,'tools','保留研究与工具使用记录','记录历史布线、仿真、复算和绘图是否使用过 AI。对照 Optica 现行政策核实工具、来源、版本、日期、用途与图注。正文、图注和补充说明须由作者独立撰写。','[本人核实的使用明细和复核责任人]',20)
    h2(d,'作者核对入口')
    p=zero(d.add_paragraph(style='09. Body First Paragraph'));fmt(p,2,5,ls=1.05,align=Align.LEFT)
    for i,(lab,url) in enumerate([
        ('General Policies','https://opg.optica.org/content/author/portal/item/review-general-policies'),
        ('Style Guide','https://opg.optica.org/content/author/portal/item/style-optica-styleguide/'),
        ('Research Article Criteria','https://opg.optica.org/resources/author/Optics_Express_Research_Article_criteria_Oct2025.pdf')]):
        if i:put(p,'     /     ',size=9,color=GREY)
        hlink(p,lab,url,ink=BLUE,size=10)
    msg(d,'请在投稿前重新查看官方网页。工作簿与初稿仅供讨论，删除内部使用标记不能改变文字来源。',small=True)
    finish(d,P/'01_Manuscript/OE_Author_Workbook.docx')

def starter():
    d=base('Author writing copy | Unfilled','Author writing copy   /   Unfilled template')
    def entry(tag,t,st='09. Body First Paragraph',front=False):
        obj=ctrl(d,'paper-'+tag,t,'['+t+']',st,False)
        if front:obj.paragraph_format.page_break_before=True
    for tag,txt,st in [
        ('title','Title','01. Title'),('authors','Authors in agreed order','02. Author - OE'),
        ('affiliations','Affiliations','03. Author Affiliation'),('email','Corresponding author and email','04. Email'),
        ('abstract','Abstract','06. Abstract Body')]:entry(tag,txt,st)
    heading(d,'Introduction')
    entry('intro','Context and prior work')
    entry('intro2','Question and scope','10. Body Subsequent Paragraph')
    heading(d,'Methods')
    for n,label in enumerate(['Geometry and constraints','Route construction and controls','Optical model and validation'],1):
        heading(d,'2.'+str(n)+'  '+label,level=2)
        entry('method'+str(n),'Author text')
    entry('equation','Editable equation','13. Equation')
    entry('figure','Figure','11. Figure')
    entry('figcap','Figure caption and applicable disclosures','12. Figure Caption Long')
    heading(d,'Results and discussion',front=True)
    for n,label in enumerate(['Geometric comparisons','Optical comparisons','Limitations'],1):
        heading(d,'3.'+str(n)+'  '+label,level=2);entry('result'+str(n),'Author text')
        if n==2:
            entry('tabcap','Table title','14. Table Caption')
            entry('tab','Table','15. Table Body')
    heading(d,'Conclusion');entry('conclusion','Author text')
    for idx,t in enumerate(['Funding','Acknowledgments','Disclosures','Data availability','Supplemental document']):
        st=['20. Funding Section Header','21. Acknowledgments Section Header','22. Disclosures Section Header','23. Data Availability Section Header','24. Supplemental Document Section'][idx]
        p=entry('matter'+str(idx),t,st)
    p=d.add_paragraph(style='25. Reference Section Header');outline(p,0);put(p,'References')
    a=ctrl(d,'paper-ref','Reference','[Reference]','26. References',False);num(a,1)
    finish(d,P/'01_Manuscript/OE_Author_Starter.docx')
if __name__=='__main__':
    wb()
    starter()

