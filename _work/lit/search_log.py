from build import R,j,PM,canonical
from requests_lit import pq
import csv,json,urllib.parse,html
records=json.loads((R/'verified_references.json').read_text('utf8'))
lib={x['doi'].casefold():x['id'] for x in records}
hits=[];log=[]
def add(api,topic,q,ct='',detail=''):
 log.append(['2026-12-16',api,topic,q,ct,detail])
for k,q in pq.items():
 data=j('query/'+k+'.json')['message']['items']
 add('Crossref REST /works?query.title',k,q,len(data),'rows=15，按接口返回顺序。逐条见 Crossref检索候选.csv')
 for ix,item in enumerate(data):
  doi=item['DOI']
  hits.append([k,ix+1,html.unescape(item.get('title',[''])[0]),doi,'https://doi.org/'+doi,lib.get(doi.casefold(),'')])
for k,qs in j('searches.json'):
 for q in qs:add('公开网页检索',k,q,'','多词分组、动态排序，无法按单条检索式还原全量命中数')
with (R/'检索记录.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['检索日期','来源','组别','检索式','保留候选行数','范围说明']);w.writerows(log)
with (R/'Crossref检索候选.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['组别','组内顺序','题名','DOI','DOI链接','本书目对应键']);w.writerows(hits)
print('crossref entries',len(hits),'distinct',len({x[3].casefold() for x in hits}),'web',len(log)-len(pq),'Europe PMC',sum(x['doi'].lower() in PM for x in records))
print('input crossref title hits',sorted({x[-1] for x in hits if x[-1]}))
print('PDF hashes',sum(bool(x['pdf_sha256']) for x in records),'OpenAlex count',sum(bool(x['openalex_id']) for x in records))
print('OE',sum(x['venue']=='Optics Express' for x in records))
print('authors count',sum(len(x['authors']) for x in records))

