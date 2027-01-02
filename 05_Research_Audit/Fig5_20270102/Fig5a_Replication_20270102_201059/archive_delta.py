"""Compare raw files and numerical centerlines only after independent solves."""
from verify_a import *
p=P.home()/'Desktop/Graduation Project'
orig_root=p/'work/1130-report-materials'
oldcold=orig_root/exp.relative_to('cold')
ref={'C4':oldcold/c.relative_to(exp)/'routes_l3d.json','E3':oldcold/n.relative_to(exp)/'E5_joint_repair_final/routes_l3d.json','V2':p/'1217-report-materials/experiments/variable_bend_radius_1024/routes_l3d.json','Z8204':p/'experiments/zero_crossing_1024/result/routes_l3d.json'}
actual={'C4':c/'routes_l3d.json','E3':ea/'routes_l3d.json','V2':v/'routes_l3d_repaired.json','Z8204':z/'result/routes_l3d.json'}
def entries(x,y,path=''):
 if x==y:return
 if type(x)==type(y)==dict:
  for k in sorted(set(x)|set(y)):yield from entries(x.get(k),y.get(k),path+'/'+k)
 elif type(x)==type(y)==list and len(x)==len(y):
  for j,(u,w) in enumerate(zip(x,y)): yield from entries(u,w,path+'/'+str(j))
 else: yield dict(path=path,archived=str(x)[:250],regenerated=str(y)[:250])
def compare(k):
 f=ref[k];s=actual[k];x=read(f);y=read(s)
 ra={r['route_id']:r for r in x.pop('routes')};rb={r['route_id']:r for r in y.pop('routes')}
 def flat(file):return {(r[1],r[2]):r for r in rc.normalize(file,k,port)}
 oa,ob=flat(f),flat(s)
 worst={i:0 for i in ra}
 for n in set(oa)|set(ob):
  if n not in oa or n not in ob or oa[n][3]!=ob[n][3]:worst[n[0]]=1e10;continue
  for d,u in zip(oa[n][4:],ob[n][4:]):
   if d==u:continue
   worst[n[0]]=max(worst[n[0]],abs(float(d)-float(u)))
 delta=list(entries(x,y))
 return dict(archived_file=str(f),archived_sha256=sha(f),regenerated_file=str(s),regenerated_sha256=sha(s),raw_equal=sha(f)==sha(s),identical_route_records=sum(ra[i]==rb[i] for i in ra),identical_parts=sum(ra[i]['parts']==rb[i]['parts'] for i in ra),centerlines_at_1e_9=sum(d<=1e-9 for d in worst.values()),maximum_field_error=max(worst.values()),file_metadata_discrepancies=len(delta),file_metadata_examples=delta[:16])
if __name__=='__main__':
 for k in sys.argv[1:] or ref:
  d=compare(k);save('difference_'+k+'.json',d)
  print(k,[(j,d[j])for j in ('raw_equal','identical_parts','centerlines_at_1e_9','maximum_field_error')],[x['path']for x in d['file_metadata_examples'][:6]])

