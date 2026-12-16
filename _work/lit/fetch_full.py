from requests_lit import run,ref_urls,search_urls
extra={'Condrat2012':'10.1109/MWSCAS.2012.6292091','Minz2007':'10.1109/TCAPT.2007.906300','Chung1991':'10.1364/JOSAA.8.000724','OEglass2016':'10.1364/OE.24.012375','Shen2026':'10.1038/s41928-026-01681-6'}
pdfs={'Arriola2013':'https://research-management.mq.edu.au/ws/portalfiles/portal/62324198/Publisher%20version%20%28open%20access%29.pdf','Vogelbacher2019':'https://arxiv.org/pdf/1910.07257','Condrat2012':'https://collections.lib.utah.edu/dl_files/9a/14/9a14fe243967129c9772f5fc2948f0f4819381e2.pdf','ICCAD2025':'https://personal.hkust-gz.edu.cn/yuzhema/papers/ICCAD2025-Ada-Routing.pdf','PHORGE2026':'https://arxiv.org/pdf/2612.19748','Minz2006':'https://gtcad.gatech.edu/www/papers/date06b.pdf'}
if __name__=='__main__':
 run([(k+'.pdf',url,{}) for k,url in pdfs.items()]+ref_urls(extra))
