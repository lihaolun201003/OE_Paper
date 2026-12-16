from pathlib import Path
import json,csv,html,unicodedata,re,hashlib
from claims2 import CLAIMS
from requests_lit import L,base
from fetch_full import extra
from more import software
R=L.parent.parent/'03_References'
R.mkdir(exist_ok=True)
D={**base,**extra,**software,'Fernandez2025':'10.1002/adom.202403427','Bishop1975':'10.1080/00029890.1975.11993807','Shyroki2008':'10.1109/TMTT.2007.914637','Hadley1992':'10.1364/OL.17.001426','Condrat2014':'10.1109/TCAD.2014.2317575','Xia2025':'10.1109/ECOC66593.2025.11263305'}
ID={'Wu2025':'ICCAD2025','Kim2026':'Shen2026','Mirshafiei2016':'OEglass2016'}
def j(fn):return json.loads((L/fn).read_text('utf8'))
def fmt(s):return ' '.join(html.unescape(s).replace('‐','-').replace('‑','-').split())
def canonical(s):return ''.join(c.casefold() for c in unicodedata.normalize('NFD',fmt(s)) if c.isalnum())
def ordered(s):return ''.join(sorted(canonical(s)))
def natural(x):return x['name'] if 'name' in x else x.get('given','')+' '+x['family']+(', '+x['suffix'] if x.get('suffix') else '')
def bib_name(x):return '{'+x['name']+'}' if 'name' in x else ', '.join(x[k] for k in ('family','suffix','given') if x.get(k))
def arxiv(name,src):
 t=(L/'other'/src).read_text('utf8')
 def tag(what):return [fmt(x) for x in re.findall(r'<meta name="citation_'+what+r'" content="([^"]+)"',t)]
 a=[]
 for s in tag('author'):
  f,g=s.split(', ',1);a.append(dict(family=f,given=g))
 doi=D[name]; assert doi.lower() in t.lower()
 num=tag('arxiv_id')[0];assert num==doi.split('.')[-2][-4:]+'.'+doi.split('.')[-1]
 return {'author':a,'title':[tag('title')[0]],'DOI':doi,'container-title':['arXiv'],'published':{'date-parts':[[int(tag('date')[0][:4])]]},'resource':{'primary':{'URL':'https://arxiv.org/abs/'+num}},'type':'preprint'}
PM={x['doi'].lower():x for x in j('pubmed/summary_europe.json')['resultList']['result']}
PM.update({x['doi'].lower():x for x in j('pubmed/hadley.json')['resultList']['result']})
LOC=list(j('local.json').items())
def compile_phorge(key):
 scope,claim,access,locator,notes,urls,idx=CLAIMS[key]
 D[key]=D['PHORGE2026']
 d=arxiv(key,'phorge.html')
 parts=d['author']
 authors=[natural(x) for x in parts]
 assert authors==['Hongjian Zhou','Haoyu Yang','Nicholas Gangi','Joaquin Matres','Rena Huang','Jiaqi Gu']
 pdftext=(L/'PHORGE2026.txt').read_text('utf8')
 assert all(a in pdftext[:280] for a in authors)
 title=d['title'][0]
 assert canonical(title)==canonical(' '.join(pdftext.strip().splitlines()[1:3]))
 doi=D[key];num=doi.split('arXiv.')[1]
 pub=d['resource']['primary']['URL']
 assert '(cs.ET)' in (L/'other/phorge.html').read_text('utf8')
 sha=hashlib.sha256((L/'PHORGE2026.pdf').read_bytes()).hexdigest()
 return dict(id=key,authors=authors,title=title,year=2026,venue='arXiv',volume='',issue='',pages='',doi=doi,url='https://doi.org/'+doi,scope=scope,claim=claim,access=access,kind='preprint',author_parts=parts,evidence_locator=locator,evidence_url=urls[0],publisher_url=pub,metadata_urls=[pub,'https://hdl.handle.net/api/handles/'+doi],extra_urls=urls,notes=notes,local_source='',pdf_sha256=sha,verified_on='2026-12-16',openalex_id=None,openalex_year=None,openalex_is_retracted=None,eprint=num,archivePrefix='arXiv',primaryClass='cs.ET')
def compile_entry(key):
 if key=='ZhouPHORGE2026':return compile_phorge(key)
 scope,claim,access,locator,notes,urls,idx=CLAIMS[key]
 raw=ID.get(key,key)
 oa=j('oa/'+raw+'.json')
 d=arxiv(key,'xia.html') if key=='Xia2026' else j('cr/'+raw+'.json')['message']
 kind=dict([('proceedings-article','inproceedings'),('journal-article','article'),('preprint','preprint')])[d['type']]
 doi=D[raw];assert doi.lower()==d['DOI'].lower()==oa['doi'].split('doi.org/')[1].lower()
 title=fmt(d['title'][0]);assert canonical(title)==canonical(oa['title']),(raw,title,oa['title'])
 assert not oa['is_retracted']
 venue=fmt(d['container-title'][0])
 year=d.get('published-print',d['published'])['date-parts'][0][0]
 assert str(year)==key[-4:],key
 volume,issue,pages=map(str,[d.get('volume',''),d.get('issue',''),d.get('page',d.get('article-number',''))])
 if key=='Suzuki2026':volume='E109-C'
 if key=='Baghsiahi2014':venue='Proceedings of SPIE, '+fmt(d['container-title'][1])
 pm=PM.get(doi.lower(),{})
 if pm:
  assert pages.split('-')[0]==pm['pageInfo'].split('-')[0], (key,pm['pageInfo'],pages)
  pages=pm['pageInfo']
  assert canonical(title)==canonical(pm['title']), (key,pm['title'],title)
  assert str(year)==str(pm['pubYear']),(key,year,pm['pubYear'])
 if key=='Hadley1992':
  assert pages in ('1426','1426-1428')
  pages='1426-1428'
  notes+=' Crossref 和 Europe PMC 仅标起页，完整页码依 Optica 及正文页眉为 1426–1428。'
 p=d['author'][:35] if key=='Virtanen2020' else d['author']
 parts=[{k:fmt(v) for k,v in x.items() if k in ['given','family','suffix','name']} for x in p]
 if key=='Suzuki2026':
  for p in parts:p['family']=p['family'].title()
 if key=='Virtanen2020':assert parts[-1]['name']=='SciPy 1.0 Contributors'
 assert len(d['author'])==len(oa['authorships']),(key,len(d['author']),len(oa['authorships']))
 authors=[natural(x) for x in parts]
 for i,(x,y) in enumerate(zip(authors,oa['authorships'])):assert ordered(x)==ordered(y['raw_author_name']),(key,i,x,y['raw_author_name'])
 if key=='Minz2006':
  parts=[dict(given='Jacob R.',family='Minz'),dict(given='Somaskanda',family='Thyagaraja'),dict(given='Sung Kyu',family='Lim')]
  authors=[natural(x) for x in parts]
  assert all(n in (L/'Minz2006.txt').read_text('utf8')[:160] for n in authors)
 pub=d['resource']['primary']['URL'].replace('http://ieeexplore','https://ieeexplore').replace('http://link.springer','https://link.springer')
 reps=['https://api.crossref.org/works/'+doi] if kind!='preprint' else [pub]
 reps+=['https://api.openalex.org/works/https://doi.org/'+doi]
 if pm:reps+=['https://pubmed.ncbi.nlm.nih.gov/'+str(pm['id'])+'/']
 local,sha='',''
 if idx:
  sha,x=LOC[idx]
  local=x['file'][0]
  assert hashlib.sha256((L.parents[2]/local).read_bytes()).hexdigest()==sha
 elif key in ('Xia2026','Vogelbacher2019','Condrat2012','Arriola2013','Condrat2014','Minz2006','Shyroki2008','Fernandez2025'):
  local_pdf=L/(('xia' if key=='Xia2026' else key)+'.pdf')
  sha=hashlib.sha256(local_pdf.read_bytes()).hexdigest()
 ret=dict(id=key,authors=authors,title=title,year=year,venue=venue,volume=volume,issue=issue,pages=pages,doi=doi,url='https://doi.org/'+doi,scope=scope,claim=claim,access=access,kind=kind,author_parts=parts,evidence_locator=locator,evidence_url=urls[0] if urls else reps[-1] if pm and not idx else pub,publisher_url=pub,metadata_urls=reps,extra_urls=urls,notes=notes,local_source=local,pdf_sha256=sha,verified_on='2026-12-16',openalex_id=oa['id'],openalex_year=oa['publication_year'],openalex_is_retracted=oa['is_retracted'])
 if kind=='preprint':ret.update(eprint=doi.split('arXiv.')[1],archivePrefix='arXiv',primaryClass='physics.optics')
 if kind=='inproceedings':ret['publisher']=fmt(d['publisher'])
 return ret
def bib(x):
 k=x['kind']
 out=['@'+('misc' if k=='preprint' else k)+'{'+x['id']+',']
 def field(s,t):
  if not t:return
  v=str(t).replace('&',r'\&').replace('%',r'\%').replace('_',r'\_')
  out.append('  '+s+' = {'+v+'},')
 field('author',' and '.join(bib_name(n) for n in x['author_parts']))
 field('title','{'+x['title']+'}')
 if k=='preprint':
  for f in ('archivePrefix','eprint','primaryClass'):field(f,x[f])
  field('note','arXiv preprint')
 else:
  field('journal' if k=='article' else 'booktitle',x['venue'])
  field('publisher',x.get('publisher'))
  field('volume',x['volume'])
  field('number',x['issue'])
  field('pages',x['pages'].replace('-','--'))
 for f in ('year','doi','url'):field(f,x[f])
 out[-1]=out[-1].rstrip(',')
 return '\n'.join(out+['}\n'])
def write():
 records=[compile_entry(k) for k in CLAIMS]
 for x in records:
  d=j('handles/'+x['doi'].replace('/','_')+'.json')
  assert d['responseCode']==1 and d['handle'].casefold()==x['doi'].casefold()
  x['handle_target']=next(t['data']['value'] for t in d['values'] if t['type']=='URL')
  assert x['handle_target'].replace('http://','https://')==x['publisher_url'].replace('http://','https://'), (x['id'],x['handle_target'],x['publisher_url'])
  x['metadata_urls'].append('https://doi.org/api/handles/'+x['doi'])
 assert len(set(x['doi'].lower() for x in records))==len(records)
 (R/'verified_references.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n','utf8')
 (R/'references.bib').write_text('\n'.join(bib(x) for x in records),'utf8')
 fields=['id','authors','title','year','venue','volume','issue','pages','doi','url','kind','access','scope','claim','evidence_locator','evidence_url','publisher_url','handle_target','metadata_urls','extra_urls','local_source','pdf_sha256','openalex_id','openalex_year','openalex_is_retracted','notes','verified_on']
 with (R/'文献核验记录.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow('引用键|署名次序|题名|刊年|刊物或会议|卷|期|页码或编号|DOI|DOI链接|类型|阅读范围|主题|可支持的英文陈述|证据定位|证据网页|出版平台|DOI注册指向|元数据交叉核验|补充核查链接|本地PDF相对项目根目录|PDF的SHA256|OpenAlex记录|OpenAlex年份|OpenAlex标记撤稿|适用边界|核验日期'.split('|'))
  for x in records:w.writerow([' | '.join(x[k]) if isinstance(x[k],list) else x[k] for k in fields])
 print(len(records),'references');print(' '.join(x['id'] for x in records));return records
if __name__=='__main__':write()


