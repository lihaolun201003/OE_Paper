from roots import *
import zipfile
files, alerts, all_runs, newer, issues=[],[],[],[],[]
start=re.compile(r'空板|白板布线|从端口(?!的)|空白板|五个种子|原始端口|独立先导|空布局|from[ _-]?(?:the[ _-]?)?(?:netlist|ports?|scratch)|port(?:s|map)?[_ -]?only|(?:blank|empty)[ _-]?(?:board|layout|start|1024)|(?:no|without)[ _-]?(?:history|seed_paths|warmstart)|random[ _-]?cold[ _-]?start',re.I)
exact=re.compile(r'(?<![.0-9])(?:2,?040|1,?995)(?:[\t ]*(?:次|lifts?|transitions?)|[\t |,;/]{1,3}(?:0[\t |,;]|1024))|(?:[Ll]ifts?|[Tt]ransitions?|升降)[^0-9\r\n]{0,18}(?:2,?040|1,?995)(?![0-9.])')
exts=set('.md .txt .log .json .csv .tsv .py .cpp .html .js .sh .ps1 .rst .err .tex .yaml .ino .toml .ts'.split())
def check(f,b):
    global checks
    checks+=1
    if b'\0' in b[:180]:return
    s=b.decode('utf-8-sig',errors='replace')
    if not s:return
    for sig,pat in [('context',start),('value',exact)]:
        h=pat.search(s)
        if h:
            alerts.append((str(f),sig,s[max(0,h.start()-20):h.end()+48].replace('\n',' ')))
    if 'validation' in str(f).lower() or f.lower().endswith(('summary.json','stats.json','metadata.json','report.json','proof.json','baseline.json','counts.json','result.json','analysis.json')):
        try:x=json.loads(s)
        except:return
        if not isinstance(x,dict):return
        def search(x,k):
            for u in (x,x.get('counts'),x.get('metrics'),x.get('geometry'),x.get('summary')):
                if isinstance(u,dict):
                    for v in k:
                        if v in u and type(u[v]) is int:return u[v]
        h=search(x,['lifts','n_lifts','sum_lifts','total_lifts','transitions','total_transitions','lift_count','transition_count','total_lift_count','total_height_changes','total_jumps','number_of_lifts','num_lifts'])
        if h is not None:
            all_runs.append((f,h,search(x,['routed','routes','channels','successful_routes']),search(x,['same_plane_crossings','crossings','same_layer_crossings']),x.get('board_sha256','')))
def clean(f):return f.replace('\\','/')
checks=0;names=0;zcount=0;zn=0
prev={r['relative_path']:(r['bytes'],r['modified_local']) for r in rows(U/'05_Research_Audit/项目完整文件索引.csv.gz')}
for root,base in [(R,''),(V.parent,'SP3D_EX/')]:
 for path,dirs,fn in os.walk('\\\\?\\'+str(root)):
    p=clean(path[4:])[len(clean(str(root))):].strip('/')
    if not p and not base:dirs[:]=[d for d in dirs if d!='OE_Paper']
    dirs[:]=[d for d in dirs if d.lower() not in {'.git','node_modules','.venv','venv','site-packages','__pycache__','__macosx','python38','libcrypto'} and not os.path.islink(os.path.join(path,d)) and not os.path.isjunction(os.path.join(path,d))]
    for file in fn:
        f=os.path.join(path,file)
        short=base+(p+'/' if p else '')+file
        names+=1
        if start.search(short):files.append((short,'path',''))
        try:
            if not base and short not in prev:newer.append(short)
            ext=os.path.splitext(file)[1].lower()
            if ext=='.zip' and not re.search('RSoft|python38|node_modules|Python3[0-9]|venv',short,re.I):
                with zipfile.ZipFile(f) as z:
                    zcount+=1
                    for item in z.infolist():
                        loc=short+'!'+item.filename
                        if start.search(item.filename):files.append((loc,'zippath',''))
                        if item.file_size<6_000_000 and os.path.splitext(item.filename)[1].lower() in exts and not re.search('node_modules|site-packages|/\\.git/',item.filename):
                            zn+=1;check(loc,z.read(item))
            elif ext in exts:
                size=os.path.getsize(f)
                if size>8_000_000 or (re.search('(RSoft|rsoft|SP3D_EX/RSoft)',short) and size>1_500_000 and not re.search('1024|validation|README|report',file,re.I)):continue
                with open(f,'rb') as t:check(short,t.read())
            elif ext=='.gz' and file.lower().endswith(('.csv.gz','.json.gz','.log.gz')) and os.path.getsize(f)<2_000_000:
                with gzip.open(f,'rb') as t:check(short,t.read(5_000_000))
        except Exception as ex:issues.append((short,str(ex)[:120]))
for name,header,data in [('matches',['item','criterion','context'],files+alerts),('changes',['new_path'],[(x,) for x in newer]),('runs',['item','H','n','intersections','digest'],all_runs),('read_issues',['file','error'],issues)]:
 with (W/('scan_'+name+'.csv')).open('w',encoding='utf-8-sig',newline='') as stream:
    wr=csv.writer(stream);wr.writerow(header);wr.writerows(data)
res=dict(filenames=names,text_or_member_scans=checks,zip_archive=zcount,zip_text_members=zn,path_hits=len(files),content_hits=len(alerts),added_project_paths_in_scope=len(newer),read_issues=len(issues),summaries_with_integer_count=len(all_runs),exact_summary_records=[q for q in all_runs if q[1] in (1995,2040)])
(Q/'checks'/'second_pass.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
print(str(res)[:1500])
