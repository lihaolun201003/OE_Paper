"""Offline replay from raw FemSIM and BeamPROP outputs. No solver, network or external package."""
from optical_sources import *

def mode():
    trace=doc(V1/'figures/data/original_sources.json')['fundamental_mode_field.csv'][0]
    raw=PROJECT/'仿真'/trace['original'].removeprefix('experiments/')
    check(record(raw)==trace['sha256'],'FemSIM file hash')
    with raw.open('rt',encoding='ascii') as f:
        next(f); next(f)
        nx,xmin,xmax,_,kind,n_eff,_,wave=next(f).split()
        ny,ymin,ymax=next(f).split()
        values=[float(v) for line in f for v in line.split()]
    nx,ny=int(nx),int(ny)
    check((nx,ny,kind,wave)==(193,193,'OUTPUT_REAL_3D','Wavelength=1.31'),'mode header')
    check(len(values)==nx*ny,'mode array')
    dx=(float(xmax)-float(xmin))/(nx-1); dy=(float(ymax)-float(ymin))/(ny-1)
    check(dx==dy==.25,'FemSIM grid')
    seen=set()
    for q in stream(V1/'figures/data/fundamental_mode_field.csv'):
        x=(float(q['x_um'])-float(xmin))/dx
        y=(float(q['y_um'])-float(ymin))/dy
        check(x==int(x) and y==int(y) and (int(x),int(y)) not in seen,'FemSIM samples')
        seen.add((int(x),int(y)))
        near(values[int(x)*ny+int(y)],q['sz_native'],'native S_z crop (raw units)',0)
    check(seen=={(x,y) for x in range(48,145) for y in range(48,145)},'97-by-97 crop')
    index=rows(V1/'optical_database/mode_properties.csv')
    guided=[r for r in index if r['configuration']=='g0.25_p24' and r['basis']=='full_vector' and r['guided_vs_cladding']=='True']
    check(len(guided)==6,'vector eigenstates')
    near(next(r['effective_index'] for r in guided if int(r['vector_index'])==0),n_eff,'FemSIM n_eff')
    return dict(mode_samples=len(seen),native_shape=[nx,ny],neff=float(n_eff),vector_states=len(guided))

def read_plane(line):
    values=list(map(float,line.split()))
    check(len(values) in (5,8) and min(values[1:5])>=0,'raw monitor format')
    z,p0,window,px,py=values[:5]
    return z,(p0,p0+px+py,window)

def inspect(folder,indices=()):
    source=(RAW/folder).resolve()
    check(source.is_relative_to(RAW),'raw folder containment')
    receipt=doc(source/'execution.json')
    check(receipt['rc']==0, 'nonzero solver return code')
    check(record(source/'design.ind')==receipt['outputs']['design.ind'],'design checksum')
    path=source/'out.mon'
    digest=hashlib.sha256()
    wanted=set(indices)|{0}
    data={}
    with path.open('rb') as f:
        for _ in range(5): digest.update(next(f))
        for n,line in enumerate(f):
            digest.update(line)
            if n in wanted: data[n]=read_plane(line)
        data[-1]=read_plane(line)
    check(wanted.issubset(data),'missing station')
    check(digest.hexdigest()==receipt['outputs']['out.mon'],'out.mon hash '+folder)
    SOURCE[rel(path)]=dict(source=rel(path),bytes=path.stat().st_size,sha256=digest.hexdigest())
    return data,n+1,digest.hexdigest(),receipt['success']

def cost(out,ref,launch,ref_launch):
    return [-10*math.log10((o/q)/(r/p)) for o,r,q,p in zip(out,ref,launch,ref_launch)]

def main():
    summary=mode()
    crossing_refs={}
    for f in sorted((RAW/'bpm_verified/straight').glob('*/attempt-*/execution.json')):
        info=doc(f)
        if info['success']: crossing_refs[info['data']['tier']]=f.parent.relative_to(RAW).as_posix()
    pairs=[]
    for kind,source in [('frame',LOCAL/'beam_pairs.csv'),('crossing',CROSS/'file_mode/bpm_native.csv'),('vertical',LOCAL/'vertical_laboratory.csv')]:
        for q in stream(source):
            if kind=='crossing':
                pairs.append((kind,q,q['local_dir'],crossing_refs[q['tier']],int(q['ref_row'])))
            elif kind=='vertical':
                pairs.append((kind,q,q['folder'],q['ref_folder'],-1))
            else:
                pairs.append((kind,q,q['path'],q['ref_path'],int(q['ref_row'])))
    refs=defaultdict(set)
    for kind,q,path,ref,index in pairs:
        if index>=0: refs[ref].add(index)
        else: refs[ref]
    reference={p:inspect(p,inds) for p,inds in refs.items()}
    out=[]; failed=0
    for kind,q,path,ref,index in pairs:
        obs,n,sha_obs,success=inspect(path)
        blank,_,sha_ref,ok=reference[ref]
        failed+=int(not success or not ok)
        check(sha_obs==q.get('monitor_sha256',q.get('mon_sha256')),'specimen ID')
        if 'reference_sha256' in q: check(sha_ref==q['reference_sha256'],'reference ID')
        z,p=obs[-1]; z0,b=blank[index]
        if kind=='vertical':
            near(z,q['z_um'],'vertical exit um')
            near(z0,q['ref_z_um'],'vertical reference exit um')
            paid=cost(p,b,obs[0][1],blank[0][1])
        else:
            check(n==int(q['rows']) and z==z0,'monitor station matching')
            near(z,q['z_end_um'],'paired exit um')
            for a,c in zip(obs[0][1],blank[0][1]): near(a,c,'input power agreement',1.e-6)
            paid=cost(p,b,[1]*3,[1]*3)
        for channel,value in zip(('fund','guided','window'),paid):
            near(value,q[channel+'_db'],kind+' '+channel+' (dB)')
        row=dict(group=kind,identifier=q.get('id',q.get('angle_deg')),tier=q.get('tier','Cartesian'),dz_um=q['dz_um'],dx_um=q['dx_um'],
                 device=path,reference=ref,reference_index=index,device_z_um=z,reference_z_um=z0,
                 device_monitor_sha256=sha_obs,reference_monitor_sha256=sha_ref)
        for i,c in enumerate(('fund','guided','window')):
            row.update({c+'_device_in':obs[0][1][i],c+'_device_out':p[i],c+'_reference_in':blank[0][1][i],
                        c+'_reference_out':b[i],c+'_db':paid[i]})
        out.append(row)
    write_csv('native_endpoints.csv',out)
    summary.update(pairs=len(out),by_group={k:sum(r['group']==k for r in out) for k in ('frame','crossing','vertical')},
                   distinct_reference_files=len(reference),original_receipts_with_false_success_in_pairs=failed,
                   monitor_count=sum(k.endswith('/out.mon') for k in SOURCE),
                   monitor_bytes=sum(v['bytes'] for k,v in SOURCE.items() if k.endswith('/out.mon')))
    check(summary['by_group']==dict(frame=609,crossing=189,vertical=10),'pair counts')
    finish('native',summary)
if __name__=='__main__': main()
