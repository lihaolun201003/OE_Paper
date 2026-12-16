from pathlib import Path
import json,math,collections
B=Path(__file__).resolve().parents[3]
R=B/'experiments/optimize_1024/result/routes_ramp.json'
o=json.loads(R.read_text())
segs=[]
for r in o['routes']:
 for i,p in enumerate(r['parts']):
  if p['kind']!='flat':continue
  for j,q in enumerate(p['primitives']):
   if q['kind']!='line':continue
   x,y=q['p0'];u,v=q['p1']
   if math.dist(q['p0'],q['p1'])<1e-4: continue
   segs.append((min(x,u),max(x,u),min(y,v),max(y,v),r['route_id'],i,j,x,y,u-x,v-y,p['z_mm']))
print('segs',len(segs))
segs.sort()
events=collections.defaultdict(list)
for i,a in enumerate(segs):
 x1,x2,y1,y2,ra,ia,ja,x,y,u,v,z1=a
 for k in range(i+1,len(segs)):
  b=segs[k]
  if b[0]>x2+1e-12:break
  if b[2]>y2+1e-12 or b[3]<y1-1e-12 or b[4]==ra:continue
  _,_,_,_,rb,ib,jb,s,t,p,q,z2=b
  if abs(z1-z2)<1e-6:continue
  det=u*q-v*p
  la=math.hypot(u,v);lb=math.hypot(p,q)
  if abs(det)<1e-6*la*lb:continue
  m=((s-x)*q-(t-y)*p)/det
  n=((s-x)*v-(t-y)*u)/det
  margin=min(m*la,(1-m)*la,n*lb,(1-n)*lb)
  if margin<1e-4:continue
  angle=math.degrees(math.asin(min(1,abs(det)/la/lb)))
  A=(ra,ia,ja,z1);B=(rb,ib,jb,z2)
  if z1>z2:A,B=B,A
  events[(A[0],B[0])].append((round(angle,6),margin,x+m*u,y+m*v,A,B))
print('pairs',len(events))
S=[]
for (a,b) in events:
 if (b,a) in events and a<b:
  for A in events[(a,b)]:
   for B in events[(b,a)]:
    S.append(((min(A[0],B[0]),min(A[1],B[1])),A,B))
print('2cycle',len(S))
for entry in sorted(S,reverse=True)[:15]:print(entry)
if not S:
 G=collections.defaultdict(set)
 for a,b in events:G[a].add(b)
 for a,b in events:
  if a>b:continue
  for c in G[b]:
   if c>a and a in G[c]:
    A=max(events[(a,b)]);B=max(events[(b,c)]);C=max(events[(c,a)])
    S.append(((min(A[0],B[0],C[0]),min(A[1],B[1],C[1])),A,B,C))
 print('3cycle',len(S))
 for entry in sorted(S,reverse=True)[:7]:print(entry)
