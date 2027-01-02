#pragma once
// Circular and R15 vertical-arc kernels, from P0 corridor/bands.cpp
// Limit the forbidden height band to the remaining vertical component of
// Euclidean clearance. Positions and lengths are mm. Grid levels are 0..19.
#include <iostream>
#include <vector>
#include <algorithm>
#include <iomanip>
#include <cmath>
#include <array>
#include <stdexcept>
#include <numeric>
using namespace std;
struct P{
    double x,y,z;
    P operator+(P b)const{return {x+b.x,y+b.y,z+b.z};}
    P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
    P operator*(double s)const{return {x*s,y*s,z*s};}
    double sq()const{return x*x+y*y;}
    double dot(P b)const{return x*b.x+y*b.y;}
    double cross(P b)const{return x*b.y-y*b.x;}
};
struct Segment{
    P p,q,c; double angle,len;
    void read(){
        cin>>p.x>>p.y>>p.z>>q.x>>q.y>>q.z>>c.x>>c.y>>c.z>>angle;
        if(!cin)throw runtime_error("truncated input");
        P v=angle?p-c:p-q;
        len=sqrt(v.sq()+v.z*v.z)*(angle?angle:1);
    }
    P at(double u)const{
        if(!angle)return p+(q-p)*u;
        return c+((p-c)*sin((1-u)*angle)+(q-c)*sin(u*angle))*(1/sin(angle));
    }
};
double step;
bool sphere;
double sqdist(P p,P a,P b){
    P v=b-a;return (p-a-v*clamp((p-a).dot(v)/v.sq(),0.,1.)).sq();
}
double distance(P a,P b,P c,P d){
    if((b-a).cross(c-a)*(b-a).cross(d-a)<0 && (d-c).cross(a-c)*(d-c).cross(b-c)<0)return 0;
    return sqrt(min({sqdist(a,c,d),sqdist(b,c,d),sqdist(c,a,b),sqdist(d,a,b)}));
}
constexpr int N=1024;
struct Bar{double lo,hi;};
struct Ramp{
    int n; double pad,extra;
    vector<Bar> levels;
} ramp[19];
void init(){
    for(int dz=-9;dz<=9;dz++)if(dz){
        auto &r=ramp[dz+9];
        double h=abs(dz)*.05,w=sqrt(h*(60-h));
        r.n=ceil((w+.05)/step);r.pad=.5*(r.n*step-w);
        r.extra=30*acos(1-h/30)-w;
        double prev=0;
        for(int j=1;j<=r.n;j++){
            double s=clamp(j*step-r.pad,0.,w),v=min(s,w-s);
            double z=(15-sqrt(225-v*v))*20;
            if(s>w*.5)z=abs(dz)-z;
            if(dz<0)z=-z;
            r.levels.push_back({min(z,prev),max(z,prev)});prev=z;
        }
    }
}
