from pathlib import Path
L=Path(__file__).resolve().parent
p=L/'claims2.py'
if 'ZhouPHORGE2026' not in p.read_text('utf8'):
 with p.open('a',encoding='utf8') as f:f.write("""
add('ZhouPHORGE2026','最新双层 Si/SiN 自动布线与电路响应',
'A recent preprint reports automatic bilayer Si/SiN routing without in-plane crossings on butterfly photonic circuit benchmarks.',
'预印本全文','arXiv:2612.19748, Section IV.A–B, Table I and Fig. 4(d)',
'2026 年 12 月 12 日的作者预印本。结果为双层片上电路仿真。OpenAlex 以 DOI 检索尚无记录，题名和作者由 arXiv 摘要页与 PDF 首页逐一比对，DOI 用 Handle 记录和 DOI 跳转核实。',['https://arxiv.org/pdf/2612.19748'])
""")
p=L/'build.py';s=p.read_text('utf8')
if 'compile_phorge' not in s:
 s=s.replace("def compile_entry(key):","""def compile_phorge(key):
 scope,claim,access,locator,notes,urls,idx=CLAIMS[key]
 D[key]=D['PHORGE2026']
 d=arxiv(key,'phorge.html')
 parts=d['author']
 authors=[natural(x) for x in parts]
 assert authors==['Hongjian Zhou','Haoyu Yang','Nicholas Gangi','Joaquin Matres','Rena Huang','Jiaqi Gu']
 pdftext=(L/'PHORGE2026.txt').read_text('utf8')
 assert all(a in pdftext[:280] for a in authors)
 title=d['title'][0]
 assert canonical(title)==canonical(' '.join(pdftext.splitlines()[1:3]))
 doi=D[key];num=doi.split('arXiv.')[1]
 pub=d['resource']['primary']['URL']
 assert '(cs.ET)' in (L/'other/phorge.html').read_text('utf8')
 sha=hashlib.sha256((L/'PHORGE2026.pdf').read_bytes()).hexdigest()
 return dict(id=key,authors=authors,title=title,year=2026,venue='arXiv',volume='',issue='',pages='',doi=doi,url='https://doi.org/'+doi,scope=scope,claim=claim,access=access,kind='preprint',author_parts=parts,evidence_locator=locator,evidence_url=urls[0],publisher_url=pub,metadata_urls=[pub,'https://hdl.handle.net/api/handles/'+doi],extra_urls=urls,notes=notes,local_source='',pdf_sha256=sha,verified_on='2026-12-16',openalex_id=None,openalex_year=None,openalex_is_retracted=None,eprint=num,archivePrefix='arXiv',primaryClass='cs.ET')
def compile_entry(key):
 if key=='ZhouPHORGE2026':return compile_phorge(key)""")
 s=s.replace(" assert len(set(x['doi'].lower() for x in records))==len(records)",""" for x in records:
  d=j('handles/'+x['doi'].replace('/','_')+'.json')
  assert d['responseCode']==1 and d['handle'].casefold()==x['doi'].casefold()
  x['handle_target']=next(t['data']['value'] for t in d['values'] if t['type']=='URL')
  assert x['handle_target'].replace('http://','https://')==x['publisher_url'].replace('http://','https://'), (x['id'],x['handle_target'],x['publisher_url'])
  x['metadata_urls'].append('https://doi.org/api/handles/'+x['doi'])
 assert len(set(x['doi'].lower() for x in records))==len(records)""").replace("'evidence_url','publisher_url','metadata_urls'","'evidence_url','publisher_url','handle_target','metadata_urls'").replace('证据网页|出版平台|元数据交叉核验','证据网页|出版平台|DOI注册指向|元数据交叉核验')
 p.write_text(s,'utf8')
from build import write
write()

