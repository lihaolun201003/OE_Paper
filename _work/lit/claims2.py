from claims import *
add('Kirkpatrick1983','模拟退火方法来源',
'Simulated annealing uses a temperature-dependent acceptance rule to explore a combinatorial search space.',
WEB,'pp. 672–673, Metropolis procedure and annealing schedule',
'原始退火文献。具体温度表、移动和目标必须来自项目实现。',['https://www2.stat.duke.edu/~scs/Courses/Stat376/Papers/TemperAnneal/KirkpatrickAnnealScience1983.pdf'])
add('Yoo2016','三维玻璃阵列、等光程、通道规模',
'An ultrafast-laser-inscribed array mapped a linear array of 256 waveguides to a 16 × 16 grid under path-length and curvature constraints.',
LOCAL,'Figs. 6 and 7',
'综述中的 256 路阵列说明早已有规模化的三维光路映射设计。避免将阵列器件视为四边板级网络。',idx=760)
add('Dangel2015','OE、光电封装、板级光互连',
'Single-mode polymer waveguides have been developed to interface silicon photonic chips with optical printed circuit boards.',
AB,'PubMed abstract','用于板级应用背景。')
add('Mirshafiei2016','OE、玻璃中介层、封装接口',
'Laser-scribed glass interposers have been investigated for short-reach optical connectivity.',
WEB,'Figs. 1–3 and 9','区分架构概念图与实际测试的耦合接口和器件。',[MIRSHAFIEI])
add('Xiao2025','OL、飞秒多次扫描、玻璃弯曲',
'Femtosecond-laser multiscan writing has been used to tailor the index distribution of tightly bent glass waveguides.',
AB,'PubMed abstract','摘要所述工作波长和制备技术不同。不可借用半径或损耗数值。')
add('Ishigure2015','OE、板级交叉、多模、折射率分布',
'Ray-tracing studies of multimode waveguide crossings have considered both crossing angle and refractive-index profile.',
AB,'PubMed abstract','摘要中的几何光学结果无法校准当前的基模模型。')
add('Sacher2017','OE、三层硅和氮化硅、平面外跨越',
'Multilayer silicon nitride-on-silicon photonics has enabled separate measurements of interlayer transitions, overpass loss and crosstalk.',
WEB,'Figs. 1 and 6–8','用来区分平面外交叉、层间转接和串扰的测量。实现方式不同于连续的玻璃路径。',[SACHER])
add('Wu2025','混合波导类别、自动布线、MILP',
'Adaptive routing with hybrid waveguide classes has used mixed-integer optimization for transition placement.',
'作者稿摘要及索引预览','Abstract and Fig. 1',
'这里的过渡是波导类型转换，与玻璃波导高度变化的物理机制不同。',[pdfs['ICCAD2025']])
add('Thomson2007','OE、早期三维玻璃扇出',
'Ultrafast inscription has been used to connect a linear fiber array to the two-dimensional core array of a multicore fiber.',
AB,'PubMed abstract','仅用于三维扇出工艺的历史背景。')
add('Shang2015','OE、氮化硅多层、垂直耦合器',
'A multilayer silicon nitride platform has combined vertical couplers with multilayer crossings.',
AB,'PubMed abstract','适合作为器件平台补充引用。')
add('Baghsiahi2014','聚合物多模、交叉角与辐射损耗',
'Measurements of multimode polymer crossings have been compared with ray-tracing predictions across crossing angles.',
LOCAL,'Figs. 3–8',
'多模光源发散及数值孔径会影响模型对比。出版物为 Proc. SPIE 8988，898807 为文章号。',idx=269)
add('Kim2026','共封装光学、应用背景综述',
'Co-packaged optics is being explored for interconnects in high-performance computing and artificial intelligence systems.',
AB,'Nature Electronics abstract',
'背景补充，避免用综述代替具体路由和损耗论断的原始证据。',['https://www.nature.com/articles/s41928-026-01681-6'])


add('ZhouPHORGE2026','最新双层 Si/SiN 自动布线与电路响应',
'A recent preprint reports automatic bilayer Si/SiN routing without in-plane crossings on butterfly photonic circuit benchmarks.',
'预印本全文','arXiv:2612.19748, Section IV.A–B, Table I and Fig. 4(d)',
'2026 年 12 月 12 日的作者预印本。结果为双层片上电路仿真。OpenAlex 以 DOI 检索尚无记录，题名和作者由 arXiv 摘要页与 PDF 首页逐一比对，DOI 用 Handle 记录和 DOI 跳转核实。',['https://arxiv.org/pdf/2612.19748'])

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

add('Shyroki2008','三维曲线坐标的 Maxwell 变换、标量近似边界',
'An exact straight-guide representation of a bent or twisted waveguide generally requires transformed permittivity and permeability tensors.',
'DTU 公开出版版全文','pp. 414–419, Eq. (1), Sections II–V and Eq. (14)',
'精确变换涉及张量与矢量项。项目采用沿平行移动标架的一阶弱导标量折射率梯度，文献无法为项目具体系数、弯曲和扭转给出误差界。',['https://backend.orbit.dtu.dk/ws/portalfiles/portal/3801367/Shyroki.pdf','https://orbit.dtu.dk/en/publications/exact-equivalent-straight-waveguide-model-for-bent-and-twisted-wa/'])
add('Hadley1992','宽角波束传播、Padé 逼近、前向直通损耗',
'Padé approximants improve the angular accuracy of the forward scalar Helmholtz propagator relative to the paraxial approximation.',
'公开作者稿网页全文及出版社摘要','pp. 1426–1428, Eqs. (1)–(6), Table 1 and Figs. 1–3',
'文中的平面波传播倾角与波导几何交角属于不同物理量。方法支持宽角近似的原理，不能据此认定特定网格收敛、实现为 Direct、所有交叉均无误差或取得全端口散射。',['https://www.researchgate.net/publication/26864570_Wide-angle_beam_propagation_using_Pade_approximant_operators','https://opg.optica.org/ol/abstract.cfm?uri=ol-17-20-1426'])

add('Bishop1975','随弧长平行移动标架、截面姿态',
'A relatively parallel normal frame supplies two transverse directions along a space curve without adding rotation about the tangent.',
'作者公开稿第 246–247 页及出版记录','pp. 246–247, relatively parallel normal fields',
'仅支撑标架定义。选择方芯实际写入姿态与光学模型仍需独立论证。采用出版社 DOI。',['https://www.researchgate.net/profile/Richard-Bishop/publication/210222830_There_is_More_than_One_Way_to_Frame_a_Curve/links/53da6f640cf2631430c824f1/There-is-More-than-One-Way-to-Frame-a-Curve.pdf','https://www.tandfonline.com/doi/full/10.1080/00029890.1975.11993807'])

add('Fernandez2025','1310 nm 飞秒直写玻璃传播损耗与材料依赖',
'Propagation-loss estimates at 1310 nm vary with glass composition and inscription conditions.',
'机构公开出版版全文，重点阅读第 4 节','Section 4 and Fig. 10',
'以零耦合损耗假设从插损折算，绝对值是上界估计。两类铝硅酸盐玻璃与方芯模型不同，仅为工艺背景，不能替代本项目测量。',['https://research-management.mq.edu.au/ws/portalfiles/portal/448190114/Advanced_Optical_Materials_-_2025_-_Fernandez_-_High_Fidelity_Waveguides_Through_Vitreous_Media_Recomposition_for_Next.pdf','https://advanced.onlinelibrary.wiley.com/doi/10.1002/adom.202403427'])
