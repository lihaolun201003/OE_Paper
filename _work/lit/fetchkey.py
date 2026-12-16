import requests, concurrent.futures as c, pathlib, json
L=pathlib.Path(__file__).resolve().parent
def get(q):
 n,url=q
 try:
  r=requests.get(url,timeout=30);print(n,r.status_code,r.url,len(r.content),r.content[:60],flush=True)
  if r.status_code==200:(L/n).write_bytes(r.content)
 except Exception as e:print(n,str(e),flush=True)
if __name__=='__main__':
 urls={'xia.pdf':'https://arxiv.org/pdf/2604.12566','xia.json':'https://api.datacite.org/dois/10.48550/arXiv.2604.12566','jlt.json':'https://api.crossref.org/works/10.1109/JLT.2023.3320908','jlt.oa':'https://api.openalex.org/works/https://doi.org/10.1109/JLT.2023.3320908','h.json':'https://api.crossref.org/works?query.title=Automatic%20high-density%20polymer%20waveguide%20layout%20for%20on-board%20high-speed%20optical%20interconnect&rows=3','jlt.ss':'https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/JLT.2023.3320908?fields=title,openAccessPdf','agent.json':'https://api.datacite.org/dois/10.48550/arXiv.2609.00065'}
 with c.ThreadPoolExecutor(4) as x:list(x.map(get,urls.items()))
