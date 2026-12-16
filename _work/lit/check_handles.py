from requests_lit import L,requests,json,c,time
all_dois=[x['doi'] for x in json.loads((L.parents[1]/'03_References'/'verified_references.json').read_text('utf8'))]+['10.48550/arXiv.2612.19748','10.48550/arXiv.2609.00065']
(L/'handles').mkdir(exist_ok=True)
def fetch(doi):
 p=L/'handles'/(doi.replace('/','_')+'.json')
 if p.exists():return
 for j in range(3):
  try:
   r=requests.get('https://doi.org/api/handles/'+doi,timeout=9)
   d=r.json()
   assert d['responseCode']==1 and d['handle'].casefold()==doi.casefold(),d
   print(doi,[v['data']['value'] for v in d['values'] if v['type']=='URL'],flush=True)
   p.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
   return
  except Exception as e:
   if j==2:print('ERROR',doi,str(e)[:120],flush=True)
   else:time.sleep(j+1)
with c.ThreadPoolExecutor(3) as ex:list(ex.map(fetch,dict.fromkeys(all_dois)))

