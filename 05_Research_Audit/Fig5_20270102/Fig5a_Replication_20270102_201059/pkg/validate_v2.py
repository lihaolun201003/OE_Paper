"""Use the verified 2,048-port table with the 1217 variable-radius validator."""
from pathlib import Path
import sys
import recount
if __name__=='__main__':
    base,geom,tag,out=sys.argv[1:]
    sys.path.insert(0,str(Path(base)/'04_validation'))
    import validate_candidate as val
    from four_side_1024.fanout1024 import common
    ports=list(recount.load_ports().values())
    endpoints={}
    for row in ports:
        for side in ('source','target'):
            normal={'S':(0.,1.),'W':(1.,0.),'N':(0.,-1.),'E':(-1.,0.)}[row[side+'_side']]
            xy=tuple(float(row[side+'_'+axis+'_mm']) for axis in ('x','y'))
            endpoints[row[side+'_endpoint']]={'routing_xy':xy,'inward':normal}
    common._ROUTES=ports
    common._ENDPOINTS=endpoints
    raise SystemExit(val.main(['--routes',geom,'--label',tag,'--out',out,'--skip-frozen']))
