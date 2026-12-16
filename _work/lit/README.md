# 文献核对工作缓存

此目录仅供本机研究复核。缓存中有来源于项目的文献文本、机构公开版、题录快照与临时检索状态，不能打包给外部收件人。正式内部交付范围为 [03_References](../../03_References) 中的书目、核验记录、定向调研及核验脚本。

- 从本目录执行 `python ../../03_References/verify_references.py --project` 可离线复核引用文件、原文献校验值以及报告中的几项数据分解。
- `handles/` 保存 DOI 注册指向的本次快照。预印本用 arXiv 原始记录，正式出版物用 `cr/` 中的 Crossref 记录。OpenAlex、PubMed 的 Europe PMC 记录分别在 `oa/`、`pubmed/`。OpenAlex 尚无 PHORGE 的 DOI 记录，已以原文、arXiv 元数据和 DOI 注册解析交叉核查。
- 报告由 `report_1.md` 至 `report_4.md` 及 `render_report.py` 中的主题表生成。检索记录由 `search_log.py` 整理。书目使用 `build.py` 与 `claims*.py` 汇合。历次调研用的探索脚本无须重新运行，重建会覆盖已导出文件。
- 早期网络日志有失败的下载与未完成的元数据接口响应，仅供诊断。优先看最后的[核验记录](../../03_References/文献核验记录.csv)。Weigel 的正文依据作者公开网页读取，表 I 图像单元未逐格复核。历史下载中名为 `weigel5.pdf` 的页面为访问提示，不含论文内容。

下载与提取仅用于本次本地研究。未向外部服务传送任何未发表设计、图表、路径坐标或作者个人材料。

