from pathlib import Path
import os, csv, json, collections, datetime, gzip, stat
base=Path(__file__).resolve().parents[2]
root=Path("\\\\?\\"+str(base.parent))
stats=collections.defaultdict(collections.Counter)
types=collections.Counter()
errors=[]
idx=base/'05_Research_Audit'
dirs=[]
def walk(path,wr,sel):
    try:
        with os.scandir(path) as scan: entries = sorted(scan,key=lambda x:x.name.lower())
    except OSError as e:
        errors.append(str(e));return
    for item in entries:
        if item.path==str(root/base.name):continue
        rel=item.path[len(str(root))+1:].replace('\\','/')
        top=rel.split('/')[0]
        try:
            s=item.stat(follow_symlinks=False)
            if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                wr.writerow([rel,'link',s.st_size,'']);continue
            if item.is_dir(follow_symlinks=False):
                dirs.append(rel);walk(item.path,wr,sel);continue
            suffix=os.path.splitext(item.name)[1].lower()
            stats[top]['files']+=1;stats[top]['bytes']+=s.st_size;types[suffix]+=1
            row=[rel,suffix,s.st_size,datetime.datetime.fromtimestamp(s.st_mtime).isoformat(timespec='seconds')]
            wr.writerow(row)
            if (suffix in ('.docx','.pptx','.pdf','.md','.bib','.tex','.doc','.ppt') or any(q in item.name.lower() for q in ['report','validat','certif','summary','metrics','ablation','audit','verify','loss_model','aggregate','figure'])) and not any(q in '/'+rel.lower()+'/' for q in ['/.git/','/node_modules/','/.venv/','/site-packages/']):sel.writerow(row)
        except OSError as e:errors.append(str(e))
with gzip.open(idx/'项目完整文件索引.csv.gz','wt',encoding='utf-8-sig',newline='') as f, (idx/'重点资料索引.csv').open('w',encoding='utf-8-sig',newline='') as h:
    wr=csv.writer(f);sel=csv.writer(h)
    for w in [wr,sel]:w.writerow(['relative_path','extension','bytes','modified_local'])
    walk(str(root),wr,sel)
out=dict(folders=len(dirs),files=sum(types.values()),bytes=sum(a['bytes'] for a in stats.values()),tops=stats,extensions=types.most_common(50),errors=errors)
(base/'_work/dirs.txt').write_text('\n'.join(dirs),encoding='utf-8')
(idx/'项目扫描统计.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False)[:4000])

