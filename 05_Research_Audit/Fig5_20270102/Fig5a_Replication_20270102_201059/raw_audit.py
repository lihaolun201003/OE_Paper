from archive_delta import *
details={}
for k in ref:
 old,new=ref[k],actual[k]
 a,b=read(old),read(new)
 meta=sorted({x['path'].split('/')[-1] for x in entries(a,b)})
 details[k]=dict(equal_after_lf=old.read_bytes().replace(b'\r\n',b'\n')==new.read_bytes().replace(b'\r\n',b'\n'),changed_fields=meta)
 print(k,details[k])
save('raw_file_fields.json',details)
