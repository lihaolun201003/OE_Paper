from requests_lit import L,requests,json,c
D=['10.48550/arXiv.2604.12566','10.48550/arXiv.2612.19748','10.48550/arXiv.2609.00065']
def check(t):
 nu,url=t
 try:
  r=requests.get(url,timeout=13,allow_redirects=False)
  print(nu,url,r.status_code,r.headers.get('location',''),str(r.text[:90]),flush=True)
  if r.status_code==200:
   p=L/'other'/('handle'+str(nu)+'.json')
   p.write_text(json.dumps(r.json(),ensure_ascii=False,indent=1),'utf8')
 except Exception as e:print(nu,type(e).__name__,str(e)[:100],flush=True)
if __name__=='__main__':
 urls=[u+d for d in D for u in ('https://doi.org/api/handles/','https://hdl.handle.net/api/handles/','https://doi.org/','https://api.datacite.org/dois/','https://api.openalex.org/works/https://doi.org/')]
 with c.ThreadPoolExecutor(3) as exe:list(exe.map(check,enumerate(urls)))

