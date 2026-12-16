# 第二版的 AI 辅助与作者复核记录

**Internal research draft — Not for submission**

记录日期为 2026 年 12 月 16 日，北京时间。范围限第二版。作者尚未签认。第一版保留其原有的工具记录。

## 使用界限

[Optica 的一般政策](https://opg.optica.org/content/author/portal/item/review-general-policies)中有关生成式 AI 的条款要求由作者撰写投稿文字。语言工具可以编辑或改善作者原创文字，单纯语法和语言润色可免披露。生成式工具不能署名，不能生成、改变或操纵原始研究数据和结果。用于图件、媒体或代码时，应交代工具类型、名称、版本、模型、来源、使用时间和具体用途。从数据制图时，相应图注也应列出工具。作者须检查内容、归属与披露的准确性。

**本次生成了完整的研究工作稿，工作范围超过语言编辑。** 中英文稿、补充材料、口述稿及审读意见仅供内部理解和查错。删除页眉、翻译或逐句替换均不能把本版转成作者原创投稿稿。建议在[作者工作簿](../01_Manuscript/OE_Author_Workbook.docx)第 4 页根据端口、图、表和证据独立写作，保留原始作者文本。若后续需要编辑正式稿，只处理作者已写成的文字。

## 工具和实际用途

| 项目 | 第二版记录 |
|---|---|
| 生成式工具 | [OpenAI Codex](https://openai.com/codex/)，OpenAI 提供的语言与编程助手。Windows 客户端版本 26.1212.4238.0。会话提供的模型名称为 GPT-6，未另行提供可核实的模型构建编号。客户端版本单列。 |
| 文字与结构 | 根据作者要求、上一版证据和研究原件重构问题、撰写中文研究故事和两份工作稿、补充材料、组会口述稿、内部审读及核查说明。文献检索与元数据核对见[引用说明](../03_References/文献定位说明.md)。 |
| 程序与复核 | 辅助编写或修订来源索引、几何量重算、损耗分解、候选约束检查、表格对照、矢量图输出和 Word 排版代码。依据已有日志、曲线、器件响应和证书回放。没有重新搜索布局或启动 RSoft。 |
| 图 1–4 与图 S1–S5 | 由助手编写或修改绘图代码，Matplotlib 根据随包记录或注明的解析关系出图。对应图注均标识 OpenAI Codex 的贡献。图 S3(a) 源于既有 FemSIM 能流数据，按峰值归一化。没有用生成式图像工具补轨迹、补场图或修饰仿真输出。逐图数据和放大倍率见[绘图说明](../02_Figures/README.md)。 |
| 数据边界 | 从研究文件抽取、去重、换算、匹配和求和，保留可回查的标识。表中空缺没有插补。未改写研究原件，未向外部存储或代码托管服务发布未公开资料。原始程序和仿真阶段曾使用何种辅助工具，仍需作者按当时的项目记录另行说明。 |
| 数值与排版环境 | 绘图用 Python 3.10.11、Matplotlib 3.10.9、NumPy 2.2.6、pandas 2.3.3、Pillow 12.3.0、PyMuPDF 1.28.2。文档使用 Python 3.12.16、python-docx 1.2.0、lxml 6.1.1、latex2mathml 3.81.1、Office 数学转换与 Microsoft Word 16.0.20625。图件和复核脚本的依赖分列在各目录。 |

文字、制图、引文工作参考 [K-Dense AI 的 Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) 中的 scientific-writing、scientific-visualization、citation-management，并使用 Word 和 PDF 文档处理流程。方法库出处为 T. Kassis, V. Agarwal, Y. He, D. Patel, and A. M. Brueckner, [Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents](https://doi.org/10.48550/arXiv.2609.00065), arXiv:2609.00065v2 (2026)。该记录用于说明写作辅助来源，未用作光学论据。

## 本次核对的官方要求

- [Optics Express 研究论文审稿标准](https://opg.optica.org/resources/author/Optics_Express_Research_Article_criteria_Oct2025.pdf)从光学主题、创新与影响、技术内容、表达质量四方面评议。具体风险及补验优先级见[审稿意见](../06_Review/审稿意见与优先补验.md)。
- 根据[期刊样式指南](https://opg.optica.org/content/author/portal/item/style-optica-styleguide/)，英文摘要按约 100 词处理。本版为 100 词，摘要不依赖图号、参考文献或档案代号。使用作者提供的 universal-template.docx，核对[模板入口](https://opg.optica.org/content/author/portal/item/templates-default/)和[投稿检查表](https://opg.optica.org/content/author/portal/item/submission-checklist/)。本版没有办理投稿。
- 以上页面于 2026 年 12 月 16 日核对。作者准备正式稿时应按届时政策复核图件、代码、资料授权、作者责任及相关披露。把模型预测写成已有测量、把内部审读写成外部评审，均与本次记录不符。

## 仍须作者确认

- [ ] 端口表来源、可公开范围和相应合作方权限。确认原研究过程中的人员分工、作者顺序、单位、通讯作者与邮箱。
- [ ] 亲自复核研究输入、几何例外、器件与接收定义、模型适用范围、图件源数据及尚未闭合的验证。
- [ ] 确认基金全称与编号、致谢、各作者利益披露、数据与代码的可用性及许可。公开链接或申请条件均未代填。
- [ ] 保留作者独立起草的稿件及修订记录。对实际留用的脚本和图逐一记录工具、用途、日期、审核者和验收结果，再按期刊当时的要求披露。
