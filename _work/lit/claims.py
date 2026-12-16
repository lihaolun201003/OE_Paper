from fetch_full import pdfs
WEIGEL='https://www.researchgate.net/publication/374704657_Design_and_Fabrication_of_Crossing-free_Waveguide_Routing_Networks_using_a_Multi-layer_Polymer-based_Photonic_Integration_Platform'
SACHER='https://www.researchgate.net/publication/321326479_Tri-layer_silicon_nitride-on-silicon_photonic_platform_for_ultra-low-loss_crossings_and_interlayer_transitions'
MIRSHAFIEI='https://www.researchgate.net/publication/303597987_Glass_interposer_for_short_reach_optical_connectivity'
CLAIMS={}
def add(key,scope,claim,access,locator,notes,extra=None,idx=None):
 CLAIMS[key]=(scope,claim,access,locator,notes,extra or [],idx)
LOCAL='本地全文'
WEB='公开全文相关章节'
AB='摘要'
PAPER='公开全文'
add('Brusberg2025','平面玻璃封装、1024 条波导、交叉角和弯曲',
'An ion-exchanged glass panel has already been laid out with 1,024 waveguides connecting an edge to a central co-packaged optics region.',
LOCAL,'Sections IV.B–C and V.C, Figs. 4, 5 and 16',
'面板布局与局部器件测量是两种证据。单侧至中心的单层布局与四边固定端口映射不同。正文和结论中的 90° 数值口径有待复核，勿移植该系数。',idx=762)
add('Castro2025','激光直写、三维数据中心互连',
'A laser-written three-dimensional optical circuit has been used to implement a folded Clos data-center fabric.',
AB,'Optica conference abstract, paper W2A.36',
'仅引用实现对象和方法。以 Optica 与 DOI 记录中的 Paul Huang 为准。',['https://opg.optica.org/abstract.cfm?uri=OFC-2025-W2A.36'])
add('Huang2020','组内二维板级布线',
'Huang et al. automated a 512-channel planar polymer-waveguide layout and evaluated how the bend radius affected the predicted channel losses.',
LOCAL,'pp. 1–3, Figs. 2 and 4–6',
'组内工作。端口模块作为图的顶点，本文的冲突图以路径为顶点。不同材料、波长和截面限制了数值比较。该会议编号为 T5-1.4。',['https://cip.sjtu.edu.cn/wordpress/index.php/result/conference/6'],764)
add('Charles2012','玻璃三维路径、相切圆弧、加工顺序',
'Path-length-matched three-dimensional photonic circuits have used rotated trajectories and tangent circular arcs to control separation and curvature.',
LOCAL,'Sections 2–4, p. 6491 and Figs. 3, 8 and 9',
'两段相切圆弧和附加第三圆弧均有先例。作者讨论直写光束经过已改性玻璃的工艺顾虑，不等于对所有平台规定统一写入顺序。',idx=758)
add('Ling2021','玻璃直写、三维自动布线',
'An automatic three-dimensional routing algorithm was used to design a laser-inscribed eight-channel fan-in/fan-out device subject to path-length, bend-radius and spacing constraints.',
LOCAL,'Section 3, Figs. 2 and 3, paper Th1A.37',
'给定器件的等光程与通道间距设计。不能据此宣称首次实现玻璃三维自动布线。',idx=761)
add('Yu2026','1310 nm 玻璃直写、弯曲损耗、模式失配',
'Laser-written glass fan-in/fan-out devices have been designed to reduce both bending radiation and mode mismatch at changes in curvature.',
LOCAL,'Sections 2–3, Eqs. (1) and (2)',
'四芯扇入扇出器件采用沟槽和偏移余弦设计，直线损耗和弯曲系数仅适用于对应工艺。卷期采用正式出版记录。',idx=763)
add('Weigel2024','聚合物多层、无交叉网络、垂直耦合',
'Weigel et al. fabricated a crossing-free 16 × 4 polymer routing network using four waveguide layers and vertical multimode-interference couplers.',
'公开作者上传版全文，表 I 图像单元未逐格核验','pp. 1511–1517, Figs. 1–5 and text adjoining Table I',
'卷期为 2024，早期在线为 2023。文中是被动路由网络，完整开关另需有源级。逐输出插损含耦合、分光等贡献，不与本项目基模附加损耗直接比较。',[WEIGEL,'https://opg.optica.org/jlt/abstract.cfm?uri=jlt-42-5-1511'])
add('Xia2026','双层氮化硅中介层、退火、交叉及损耗',
'Xia et al. optimized the layer assignment of a two-layer silicon nitride interposer for a fully connected 12-node network and measured the fabricated interposer.',
'预印本全文','arXiv:2604.12566, pp. 1–5, Figs. 1–3',
'双层实测与单层预测比较。交叉按互连链路计数，与逐波导事件数不同。不得标为期刊论文或与 ECOC 同题组报告合并。',['https://arxiv.org/pdf/2604.12566'])
add('Condrat2012','平面集成光学布线、MILP',
'Mixed-integer linear optimization has been applied to global optical routing with length, bend and crossing costs.',
PAPER,'Section 5 and Fig. 2',
'全局布线已有整数规划先例。本文的路径库、互斥约束及证书范围另行定义。',[pdfs['Condrat2012']])
add('Deng2025','硅光、损耗感知、自动布线',
'Loss-aware silicon photonic routing has incorporated propagation, bend and crossing costs in the search for a path.',
LOCAL,'Fig. 7 and Table I',
'已有分项损耗优化和不同目标对照。平台、器件库及过渡代价与本项目不同。',idx=759)
add('Zhou2026','硅光、曲线详细布线、设计规则',
'LiDAR 2.0 integrates curvilinear detailed routing with insertion-loss estimation and design-rule-aware crossing placement.',
'本地作者预印本全文，核对正式卷期','arXiv:2505.17239v2, Sections III–IV',
'采用 2026 正式卷期及 Ziang Yin 的作者拼写，DOI 与早期在线年份为 2025。方法取自作者稿。',['https://arxiv.org/abs/2505.17239v2','https://asu.elsevierpure.com/en/publications/lidar-20-hierarchical-curvy-waveguide-detailed-routing-for-large-/'],757)
add('Kirkpatrick1983','模拟退火方法来源',
'Simulated annealing uses a temperature-dependent acceptance rule to explore a combinatorial search space.',
'书目及摘要','Science 220, 671–680, abstract',
'原始退火文献。具体温度表、移动和目标必须来自项目实现。')
add('Virtanen2020','SciPy 科学计算库',
'SciPy provides open-source numerical algorithms for scientific computing in Python.',
'期刊记录及项目官方引用、接口、版本说明','SciPy citation page and scipy.optimize.milp documentation',
'按 SciPy 官方署名保留 34 位个人作者及集合署名。论文发表于 milp API 推出前，接口在 SciPy 1.9.0 引入，单独见官方文档。',['https://scipy.org/citing-scipy/','https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html','https://docs.scipy.org/doc/scipy-1.9.0/release.1.9.0.html','https://www.nature.com/articles/s41592-020-0772-5'])
add('Huangfu2018','HiGHS 推荐算法引用、线性规划内核',
'Huangfu and Hall developed parallel methods for the dual revised simplex algorithm.',
'期刊摘要及 HiGHS 官网','Mathematical Programming Computation 10, 119–142 and HiGHS citation guidance',
'卷期为 2018，在线为 2017。论文介绍 LP 算法，MILP 接口、求解状态和证书必须另查软件文档及本地求解输出。',['https://highs.dev/','https://link.springer.com/article/10.1007/s12532-017-0130-5'])
add('Suzuki2026','单层及叠层二氧化硅 PLC、交叉角',
'Measurements on silica planar lightwave circuits illustrate how crossing losses depend on angle and vertical separation.',
WEB,'Section 3, Fig. 3',
'2026 正式刊期，卷号按出版商印刷为 E109-C。低于串扰检测限不等于零。曲线不可直接替代玻璃直写平台的参数。',['https://globals.ieice.org/en_transactions/electronics/10.1587/transele.2025ECP5032/_f'])
add('Arriola2013','OE 写作、三维器件、弯曲与实测',
'Arriola et al. compared measured bend transmission with beam-propagation calculations for laser-written glass waveguides.',
PAPER,'Section 3, Figs. 1, 5 and 6',
'先提供器件及波导结构，再比较模型与测试。工艺、波长及尺寸须单独说明。',[pdfs['Arriola2013'],'https://arxiv.org/abs/1302.2658'])
add('Vogelbacher2019','OE 写作、弯曲辐射与过渡损耗',
'Partial Euler bends illustrate the trade-off between radiative loss and transition loss at changes in curvature.',
'作者预印本全文，核对正式卷期','arXiv:1910.07257, Figs. 1–3, 6 and 9',
'部分欧拉弯曲为氮化硅实例。学习几何定义、数值交叉验证和分项解释。',[pdfs['Vogelbacher2019']])

