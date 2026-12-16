from pathlib import Path
import requests,time,json,csv,os,concurrent.futures as c,re,urllib.parse,datetime
L=Path(__file__).resolve().parent
for p in ['cr','oa','query','datacite']:(L/p).mkdir(exist_ok=True)
def get(code):
 f,url,q=code
 p=L/f
 if p.exists() and (p.suffix=='.json' or p.read_bytes()[:4]==b'%PDF'):return
 status='n/a'
 for i in range(4):
  try:
   r=requests.get(url,params=q,timeout=18)
   if r.status_code==200:
    if p.suffix=='.json':data=r.json();v=json.dumps(data,ensure_ascii=False,indent=1);p.write_text(v,encoding='utf8')
    elif p.suffix=='.pdf' and r.content.startswith(b'%PDF'):p.write_bytes(r.content)
    elif p.suffix=='.html' and r.content.startswith(b'<!DOCTYPE html>'):p.write_bytes(r.content)
    else:raise ValueError('Not the expected file')
    print('ok',f,flush=True);return
   status=str(r.status_code)
   if r.status_code in [404,401,403]:break
  except Exception as e:status=str(e)[:90]
  time.sleep(2+i*1.1)
 print('FAIL',f,status,flush=True)
def ref_urls(items):
 queries=[]
 for k,doi in items.items():
  if doi.startswith('10.48550/'):
   queries.append(('datacite/'+k+'.json','https://api.datacite.org/dois/'+doi,{}))
  else:
   queries.append(('cr/'+k+'.json','https://api.crossref.org/works/'+doi,{}))
  queries.append(('oa/'+k+'.json','https://api.openalex.org/works/https://doi.org/'+doi,{}))
 return queries
def run(queries):
 with c.ThreadPoolExecutor(3) as ex:list(ex.map(get,queries))
base={'Brusberg2025':'10.1109/TCPMT.2025.3526500','Huang2020':'10.1109/OECC48412.2020.9273659','Weigel2024':'10.1109/JLT.2023.3320908','Xia2026':'10.48550/arXiv.2604.12566','Ling2021':'10.1364/OFC.2021.Th1A.37','Yu2026':'10.1002/adpr.70241','Charles2012':'10.1364/AO.51.006489','Deng2025':'10.1109/JLT.2025.3566775','Zhou2026':'10.1109/TCAD.2025.3624197','Yoo2016':'10.1038/micronano.2016.30','Castro2025':'10.1364/OFC.2025.W2A.36','Suzuki2026':'10.1587/transele.2025ECP5032','Sacher2017':'10.1364/OE.25.030862','Arriola2013':'10.1364/OE.21.002978','Thomson2007':'10.1364/OE.15.011691','Xiao2025':'10.1364/OL.551272','Dangel2015':'10.1364/OE.23.004736','Vogelbacher2019':'10.1364/OE.27.031394','Ishigure2015':'10.1364/OE.23.022262','Kirkpatrick1983':'10.1126/science.220.4598.671','Minz2006':'10.1109/DATE.2006.244180','ICCAD2025':'10.1109/ICCAD66269.2025.11240866','Shang2015':'10.1364/OE.23.021334','Baghsiahi2014':'10.1117/12.2039860','Kassis2026':'10.48550/arXiv.2609.00065','PHORGE2026':'10.48550/arXiv.2612.19748'}
pq={'condrat':'A Methodology for Physical Design Automation for Integrated Optics','xia':'Scalable 3D silicon nitride photonic interposer for high-density optical interconnects','minz':'Optical routing for 3-D system-on-package','hybrid':'Optical Routing for Three-dimensional Photonic Circuits with hybrid waveguides','thomson':'Femtosecond waveguide array glass routing 121 three-dimensional','fabric':'three dimensional laser-written optical interconnects glass waveguide 1024 routing','autoglass':'Automatic 3D waveguide routing glass optical interconnect','crossings':'glass waveguide crossing loss angle dependence 1310 glass optical interposer','board':'3D board-level optical interconnect waveguide automatic optical routing high density multilayer','bpm':'A comparison of finite-difference and Fourier-transform solutions of the paraxial wave equation'}
def search_urls(pq):
 return [(f'query/{k}.json','https://api.crossref.org/works',{'query.title':v, 'rows':15,'select':'DOI,title,published,container-title,author,volume,issue,page'}) for k,v in pq.items()]
if __name__=='__main__':
 run(ref_urls(base)[:6]+search_urls(pq)+ref_urls(base)[6:])
