"""Geometry for plots. Lengths are analytic, not polyline sums. Units are mm."""
import math, numpy as np
def tangent(q, end):
    if q['kind']=='line':
        v=np.subtract(q['p1'],q['p0'])
        return v/np.linalg.norm(v)
    t=q['start_angle']+(q['sweep'] if end else 0)
    return np.sign(q['sweep'])*np.array([-np.sin(t),np.cos(t)])
def arc2(q,deg):
    if q['kind']=='line':
        pts=np.array([q['p0'],q['p1']])
        return pts,math.dist(*pts)
    assert q['kind']=='arc'
    a=q['start_angle'];b=q['sweep'];r=q['radius']
    ts=a+np.linspace(0,b,max(3,1+math.ceil(abs(b)*180/math.pi/deg)))
    return np.array(q['center'])+r*np.c_[np.cos(ts),np.sin(ts)],abs(b*r)
def arc3(q,deg):
    a,b=np.array(q['start']),np.array(q['end'])
    if q['kind']=='line3':return np.stack([a,b]),math.dist(a,b)
    c=np.array(q['center']);r=q['radius_mm'];u=a-c
    theta=abs(q['sweep_rad'])
    assert 0<theta<np.pi
    v=(b-c-u*np.cos(theta))/np.sin(theta)
    t=np.linspace(0,theta,max(4,1+math.ceil(theta*180/math.pi/deg)))[:,None]
    return c+np.cos(t)*u+np.sin(t)*v,theta*r
def transition(q,deg):
    r=q['radius_mm'];a=q['theta_rad'];sgn=np.sign(q['z1']-q['z0'])
    th=np.linspace(0,a,max(6,1+math.ceil(a*180/math.pi/deg)))
    x=r*np.sin(th);z=sgn*r*(1-np.cos(th))
    x=np.r_[x,2*x[-1]-x[-2::-1]]
    z=np.r_[z,2*z[-1]-z[-2::-1]]
    return np.c_[q['start']+x[:,None]*np.array(q['direction']),z+q['z0']],2*a*r
def pieces(route,deg=1.0):
    for k,p in enumerate(route['parts']):
        if p['kind']=='flat':
            for q in p['primitives']:
                xy,length=arc2(q,deg)
                yield k,q['kind'],np.c_[xy,np.full(len(xy),p['z_mm'])],length
        elif p['kind']=='transition':
            points,length=transition(p,deg)
            yield k,'transition',points,length
        else:
            assert p['kind'] in ['skew_turn','through_ramp','long_ramp']
            for q in p['pieces']:
                points,length=arc3(q,deg)
                yield k,q['kind'],points,length
def trace(route,deg=1.0):
    parts=[];s=0
    for k,q,x,l in pieces(route,deg):
        if parts:
            assert np.linalg.norm(parts[-1][-1,:3]-x[0])<2e-6,(route['route_id'],k)
        parts.append(np.c_[x,np.linspace(s,s+l,len(x)),np.full(len(x),k)])
        s+=l
    return np.concatenate(parts)
def three_d(points,angle=-37,elev=32,stretch=30):
    """Orthographic, no perspective; input is a matrix with columns x, y, z."""
    az=np.radians(angle);el=np.radians(elev)
    v=np.array([[np.cos(az),-np.sin(az)*np.sin(el)],
                [np.sin(az),np.cos(az)*np.sin(el)],
                [0.,stretch*np.cos(el)]])
    return np.asarray(points)[:,:3]@v

