# Optics Express 研究论文规范与本地模板核对

**Internal research draft — Not for submission**  
核对日期为 2026 年 12 月 16 日。目标类型是 Optics Express 的 Research Article。以下把期刊明确要求、本次内部排版选择和作者待办分开。正式投稿当日应以期刊网页及投稿系统显示的版本为准。

## 1　编辑首先会判断什么

[Optics Express 研究论文评审标准](https://opg.optica.org/resources/author/Optics_Express_Research_Article_criteria_Oct2025.pdf) 的前 3 项关注光学是否居于核心、相对既有工作的新增认识及其影响、技术证据能否支撑结论。另评表述和补充材料。前三项若出现偏低评价通常很难接收。需要重大修改的工作可能要作为新稿重投。12 页是本稿的内部篇幅选择，作者提出的 10–14 页未被当作期刊硬性页限。

- 主文保留器件接收到板级预算的定义、两组条件不同的反例、固定端口下的下界及有限库证书范围。读者不打开附件也能判断主结论。
- 补充文件扩展受控对照、证明、网格、敏感性与工艺假设。模拟预审见 [审稿意见](../06_Review/模拟审稿意见.md)。作者需决定核心主张是否需要新的整路证据。
- [Optica 投稿检查表](https://opg.optica.org/content/author/portal/item/submission-checklist/) 用于正式稿的文件与声明核对。当前未生成投稿账户记录、投递信或作者签署声明。

## 2　模板使用记录

[官方模板页](https://opg.optica.org/content/author/portal/item/templates-default/) 显示模板栏目日期为 2026 年 11 月 3 日。本次遵从作者指定的本地 `Downloads/universal-template.docx`。未用网上文件替换作者模板，也未假定本地版本必然与网页附件逐字节相同。

原文件与本地只读参考副本的 SHA-256 均为 `311e46ff6938f522a6e120cb22d9ad84f73b05bda206bfae4e8478f49cfd972a`。原例文共 6 页，逐页核对标题、正文、公式、插图、表格、声明和参考文献。样例内容、身份、示例图、超链接、隐藏属性和原书签均未沿用。正文从空的文档主体重建，保留原节属性和版式资源。

| 原始属性 | 实际处理 |
|---|---|
| 纸张、边距 | 单栏 Letter，612 × 792 pt。左右 117.35 pt，上下 93.60 pt。正文宽 377.30 pt。页眉与页脚位置距纸边 36 pt。 |
| 文档资源 | 对 `word/styles.xml`、`word/numbering.xml`、`word/fontTable.xml`、`word/theme/theme1.xml`、`word/webSettings.xml` 逐字节比对。 |
| 首页 | 对照 `01. Title`、`02. Author - OE`、`03. Author Affiliation`、`04. Email` 和模板中的摘要样式。未确认项保留提示。 |
| 结构 | 采用 `08. Section Header 1/2` 两级标题，用 `09. Body First Paragraph` 与 `10. Body Subsequent Paragraph` 区分段首。英文 5 节，中文结构、编号、数据相同。 |
| 图件 | `11. Figure` 配下方 `12. Figure Caption Long`，采用长图注，未强制使用短图注。DOCX 内保存 600 dpi PNG 和替代文字。Word 导出后用同一来源矢量图恢复打印图框，保留正文内容流。 |
| 公式 | `13. Equation` 正文独立式 (1)–(7)，补充材料 (S1)–(S10)。结构化行内及独立数学对象均为原生 OMML，编号用右制表位。 |
| 表格 | `14. Table Caption` 在上，`15. Table Body` 与 `16. Table Footnote`。使用可编辑单元格和三线表。 |
| 文后 | 原有经费、致谢、披露、数据可用性和补充文档样式。`25. Reference Section Header` 和 `26. References` 配模板编号。题名链接到 DOI，预印本另链 arXiv。 |
| 组内专用 | 页眉加入状态标志，页脚加简题与页码。中文使用宋体和微软雅黑等相应字体。工作簿和空白稿使用 Word 富文本控件。没有复制样例作者、单位、CC 许可或利益声明。 |

[结构结果](checks/document_structure.csv) 记录各版本页数、对象数和文件摘要。[逐页检查](checks/page_preflight.csv) 记录页眉页脚、图框、正文包围盒和链接区域。中文行尾全角标点可能悬挂在排版宽度以外，已检查纸面无裁切。原始模板的结构提取记录和六页预览留在本机 `_work/template`。

## 3　标题、摘要和引文

按 [Optica 期刊样式指南](https://opg.optica.org/content/author/portal/item/style-optica-styleguide/) 核查。题名写明三维光波导、玻璃介质和通道数，删去优先权词与未经比较的密度领先暗示。英文摘要正文 98 词，包含问题、方法、主要数字和边界，能独立阅读。引用从引言开始，按首次出现顺序编号，连续项压缩为范围。多于三位作者的文后条目列前三位后接 et al.。完整作者顺序保留在 [核验记录](../03_References/文献核验记录.csv)。

两稿各有 25 项主文引用，含两篇明确标识的预印本。文献库共 36 条，其余 11 条保留为调研与写作参考。[引用顺序](../03_References/正文引用顺序.csv) 与 [正文 BibTeX](../03_References/cited_references.bib) 一致。Supplement 1 的编号沿用主文。若以后补入学位论文或数据集，须从正文首次出现处重新编号并核对补充材料。

## 4　作者在正式稿前需要办理的事项

1. **作者和贡献。** 依 [Optica 科研发表伦理指南](https://opg.optica.org/resources/author/ethical_guidelines.pdf) 核实全部作者的实际贡献、署名顺序、单位、通讯作者、投稿知情与末稿确认。逐人核实经费和利益关系。不能把未知状态写作无资助或无利益冲突。
2. **本科论文及先前公开。** [一般政策的学位论文条款](https://opg.optica.org/content/author/portal/item/review-general-policies) 允许在符合先前商业发表和权属条件时纳入学位论文材料。若适用，应告知编辑、确认保有相应版权，并完整引用纸质或电子版本。先确认是否已经正式存档、最终题名、授予学校、年份、公开地址和许可。第四轮修订文件无法单独证明最终学位论文题录。如已有会议出版物，另核对其独立引用、扩展内容及声明。组会材料和公开仓库须按实际公开范围核查。
3. **数据可用性。** [一般政策的数据条款](https://opg.optica.org/content/author/portal/item/review-general-policies) 区分随文数据、外部数据集、无法公开及未产生或分析数据等情形。本研究有数据。需要确认可释放的端口映射、路径、脚本与求解器输出，注明公开数据的持久标识及引用，或说明限制和真实获取途径。不能把本地压缩包写成公开数据库，也不能未经许可承诺按请求提供。
4. **AI 使用。** [一般政策的 AI 条款](https://opg.optica.org/content/author/portal/item/review-general-policies) 约束文本生成与科研图、代码的披露。本工作稿仅供内部研究，不能通过删页眉、翻译或简单改写转为投稿文本。用作者独立完成的稿件与署名团队确认的数据重新组织正式稿。逐图及代码用途详见 [AI 辅助使用记录](AI辅助使用记录.md)。
5. **提交前检查。** 回看 [官方检查表](https://opg.optica.org/content/author/portal/item/submission-checklist/)，重新确认当前模板、补充格式、作者声明、图片版权、预印本的发表状态和文件可读性。若采用新器件模型，要重新出所有相关图、表、摘要、正文与补充件。不得只改一处日期或结果。
