from requests_lit import run,ref_urls,pq,search_urls,L,json
software={'Virtanen2020':'10.1038/s41592-019-0686-2','Huangfu2018':'10.1007/s12532-017-0130-5'}
if __name__=='__main__':
 (L/'pubmed').mkdir(exist_ok=True)
 (L/'other').mkdir(exist_ok=True)
 pmids={p.stem:json.loads(p.read_text('utf8')).get('ids',{}).get('pmid') for p in (L/'oa').glob('*.json')}
 ids=','.join(url.split('/')[-1] for k,url in pmids.items() if url)
 pmquery=[('pubmed/summary.json','https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi',{'db':'pubmed','id':ids,'retmode':'json'}),('pubmed/summary_europe.json','https://www.ebi.ac.uk/europepmc/webservices/rest/search',{'query':'('+ ' OR '.join('EXT_ID:'+x for x in ids.split(','))+') AND SRC:MED','format':'json','resultType':'core'}),('other/xia.html','https://arxiv.org/abs/2604.12566',{}),('other/agent.html','https://arxiv.org/abs/2609.00065',{})]
 run(ref_urls(software)+search_urls({'xia':pq['xia']})+pmquery)
