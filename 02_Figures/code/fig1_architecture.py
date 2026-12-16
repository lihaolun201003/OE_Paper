"""Link diagram, orthographic 3D paths, edge connector and height stack."""
from style import *
ports=data('F1_ports')
rules=geom('F1_stack.json')
routes=board('Z1778')
edge=[]
for r in ports.itertuples():
    edge.extend([(r.src,r.x0_mm,r.y0_mm,r.z_um),(r.dst,r.x1_mm,r.y1_mm,r.z_um)])
a=pd.DataFrame(edge,columns=['name','x','y','z'])
a['conn']=a.name.str.split(':').str[0]
assert len(a)==2048 and a.conn.nunique()==64
levels=sorted([1000*v for v in rules['plane_heights_mm'].values()])
assert len(levels)==20
def conn_lines():
    for k,g in a.groupby('conn',sort=True):
        v=g.loc[g.z==25,['x','y']].sort_values(['x','y']).values[[0,-1]]
        yield k,v
fig=start(251)
panel(fig,1,0,'a','Fixed port pairs')
panel(fig,181,0,'b','Selected three-dimensional paths')
ax=box(fig,11,13,148,148,True)
ax.set(xlim=(-10,160),ylim=(-10,160),aspect='equal')
ax.add_patch(Rectangle((0,0),150,150,facecolor='#FCFDFE',edgecolor=INK,lw=.55,zorder=0))
grp=[[],[],[]]
for r in ports.itertuples():
    p=np.array([r.x0_mm,r.y0_mm]);q=np.array([r.x1_mm,r.y1_mm])
    if r.side0==r.side1:
        # Only this schematic offsets same-edge links, with both true endpoints retained.
        inward={'N':(0,-1),'W':(1,0),'E':(-1,0),'S':(0,1)}[r.side0]
        t=np.linspace(0,1,49)[:,None]
        grp[2].append((1-t)*p+t*q+4*t*(1-t)*np.array(inward)*np.linalg.norm(q-p)*.24)
    elif {r.side0,r.side1} in [{'E','W'},{'N','S'}]:grp[0].append(np.array([p,q]))
    else:grp[1].append(np.array([p,q]))
assert [len(q) for q in grp]==[256,400,368]
for j,(g,col) in enumerate(zip(grp,[BLUE,TEAL,ORANGE])):
    ax.add_collection(LineCollection(g,colors=col,linewidth=.19,alpha=[.47,.46,.57][j],zorder=1))
for name,v in conn_lines():ax.plot(*v.T,color=INK,lw=1.85,solid_capstyle='butt',zorder=3)
for x,y,s in [(75,156,'N'),(75,-6,'S'),(-6,75,'W'),(156,75,'E')]:
    ax.text(x,y,s,ha='center',va='center',weight='bold',fontsize=7.3)
label(fig,85,165,'1,024 links  /  2,048 ports',7.35,GREY,ha='center')
# The slab and paths are shown by the same orthographic transformation.
ax=box(fig,179,14,196,139,True)
z0,z1=rules['glass_z_range_mm']
corners=np.array([[0,0],[150,0],[150,150],[0,150]])
def project(p):return three_d(p,angle=-33,elev=31,stretch=32)
def face(z):return project(np.c_[corners,np.full(4,z)])
bottom=face(z0);top=face(z1)
for p,col in [(bottom,'#E9F1F6'),(np.vstack([bottom[[0,1]],top[[1,0]]]),'#E4EFF4'),
              (np.vstack([bottom[[3,0]],top[[0,3]]]),'#DCEAF2'),(top,'#F2F8FB')]:
    ax.add_patch(Polygon(p,closed=True,facecolor=col,edgecolor='#7B96A7',lw=.62))
for f in np.linspace(z0,z1,5)[1:-1]:
    c=face(f);ax.plot(*c[[3,0,1]].T,lw=.37,color='#B3CAD7')
for name,v in conn_lines():
    for z in [.025,.525]:
        ax.plot(*project(np.c_[v,np.full(2,z)]).T,c='#7895A8',lw=1.15,solid_capstyle='butt')
for i in (24,121,171,216,341,637,741,827,871):
    t=trace(routes[i-1],.5)
    p=project(t);col=BLUE if t[0,2]<.1 else ORANGE
    ax.plot(*p.T,c=col,lw=1.01,path_effects=halo(1.82),zorder=4)
    ax.scatter(*p[[0,-1]].T,s=7,c=col,edgecolors=WHITE,lw=.37,zorder=5)
ax.set(xlim=(top[:,0].min()-6,top[:,0].max()+6),ylim=(bottom[:,1].min()-6,top[:,1].max()+6),aspect='equal')
light(ax,-76,103,'z ×32',ha='left',weight='bold')
# Orientation axes, shown with unit visual length.
for v,s in zip(project(np.eye(3)),['x','y','z']):
    b=np.array([81.,-7]);v=v/np.linalg.norm(v)
    ax.annotate('',b+v*13,b,arrowprops=dict(arrowstyle='-|>',lw=.6,color=INK,mutation_scale=4,shrinkA=0,shrinkB=0))
    ax.text(*(b+v*18),s,ha='center',va='center',style='italic',fontsize=7.2)
label(fig,277,155,'150 × 150 × 1 mm³ glass substrate',7.45,INK,ha='center')
label(fig,277,165,'64 edge connectors, 16 per side',7.35,GREY,ha='center')
panel(fig,1,176,'c','One connector, north edge')
panel(fig,181,176,'d','Available routing heights')
ax=box(fig,27,195,133,34)
s=a.loc[a.conn=='N01']
ax.set(xlim=(5.425,9.575),ylim=(-350,650),yticks=[25,525],xticks=[5.625,7.5,9.375],xticklabels=['5.625','7.5','9.375'])
ax.set_facecolor(PALE);ax.spines[:].set_visible(True)
ax.tick_params(length=2)
for z,mark,col in [(25,'o',BLUE),(525,'s',ORANGE)]:
    e=s.loc[s.z==z]
    ax.scatter(e.x,e.z,marker=mark,facecolor=col,edgecolor=WHITE,lw=.32,s=12,zorder=3)
ax.text(7.5,273,'250 µm pitch',color=INK,fontsize=7.1,ha='center',va='center')
ax.set(xlabel='x (mm)',ylabel='z (µm)')
ax=box(fig,213,192,158,54)
ax.set(xlim=(0,1),ylim=(-350,650),xticks=[],yticks=[-350,150,650])
ax.set_ylabel('z (µm)')
ax.spines['bottom'].set_visible(False)
ax.add_patch(Rectangle((0,-350),.38,1000,facecolor=WHITE,edgecolor=GREY,lw=.55))
for z in levels:
    color={25:BLUE,525:ORANGE}.get(z,'#7493A8')
    special=z in [25,525]
    ax.plot([0,.44 if special else .38],[z,z],c=color,lw=1.3 if special else .48,solid_capstyle='butt')
ax.text(.455,525,'Ports at 525 µm',ha='left',va='center',color=ORANGE,weight='bold',fontsize=7.2)
ax.text(.455,25,'Ports at 25 µm',ha='left',va='center',color=BLUE,weight='bold',fontsize=7.2)
ax.text(.455,273,'50 µm spacing',ha='left',va='center',color=GREY,fontsize=7.2)
ax.text(.455,-227,'20 heights in total',ha='left',va='center',color=GREY,fontsize=7.2)
export(fig,'Fig1_Architecture','Fixed glass interconnect. Schematic links and selected analytic paths.')

