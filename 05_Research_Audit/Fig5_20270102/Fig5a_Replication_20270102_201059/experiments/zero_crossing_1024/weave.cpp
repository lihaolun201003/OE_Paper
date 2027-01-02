// Height scheduling on tangent-connected, fixed planar paths.
// A cell covers a whole subarc or subsegment, not a point sample.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
constexpr int N=1024, Z=20, D=9;
constexpr float INF=1e20f;
double step=.4;
double margin=.24;
using Row=array<float,Z>;
struct Pt {
    double x,y;
    Pt operator-(Pt p) const {return {x-p.x,y-p.y};}
    Pt operator+(Pt p) const {return {x+p.x,y+p.y};}
    Pt operator*(double f) const {return {x*f,y*f};}
    double dot(Pt p) const {return x*p.x+y*p.y;}
    double cross(Pt p) const {return x*p.y-y*p.x;}
    double sq() const {return dot(*this);}
};
double dsq(Pt a,Pt b,Pt p){
    Pt d=b-a;
    return ((p-a)-d*clamp((p-a).dot(d)/d.sq(),0.,1.)).sq();
}
struct Cell {
    Pt a,b;
    int id, seg, run; // number of complete straight cells remaining
    double u;
    float weight=1;
    unsigned mask=0;
    float hist[Z]{};
    vector<int> adj;
};
vector<Cell> cells;
bool touch(const Cell &x,const Cell &y){
    auto a=x.a,b=x.b,c=y.a,d=y.b;
    double lim=.081+step*step/59.;  // includes the maximum sagitta of both chords
    if(max(a.x,b.x)+lim<min(c.x,d.x)||max(c.x,d.x)+lim<min(a.x,b.x)
      ||max(a.y,b.y)+lim<min(c.y,d.y)||max(c.y,d.y)+lim<min(a.y,b.y)) return false;
    Pt u=b-a,v=d-c;
    if(u.cross(c-a)*u.cross(d-a)<0 && v.cross(a-c)*v.cross(b-c)<0) return true;
    return min({dsq(a,b,c),dsq(a,b,d),dsq(c,d,a),dsq(c,d,b)})<=lim*lim;
}
struct Jump {int i,from,to;};
struct Path {
    int id,src,init,first,n,base;
    vector<Jump> jumps;
    Cell &cell(int i) {return cells[first+i];}
} p[N+1];
struct Ramp {
    int n=0;
    double pad;
    int lo[Z],hi[Z]; // half-open interval where this layer is occupied
    vector<unsigned> mask;
} ramp[Z][Z];
void init_ramp(int a,int b){
    auto &r=ramp[a][b]; int dz=abs(b-a);
    double h=.05*dz, span=sqrt(h*(60-h));
    r.n=int(ceil((span+.14)/step));
    r.pad=(r.n*step-span)*.5;
    auto z=[&](double s){
        double u=clamp(s-r.pad,0.,span);
        double v=min(u,span-u);
        double t=20*(15.-sqrt(225-v*v));
        return a+(b>a?1:-1)*(u<span*.5?t:dz-t);
    };
    for(int k=0;k<Z;k++) r.lo[k]=r.n,r.hi[k]=0;
    for(int j=0;j<r.n;j++){
        unsigned m=0;
        double z0=z(j*step),z1=z((j+1)*step);
        for(int k=0;k<Z;k++) if(k>min(z0,z1)-1-margin && k<max(z0,z1)+1+margin){
            m|=1u<<k; r.lo[k]=min(r.lo[k],j); r.hi[k]=j+1;
        }
        r.mask.push_back(m);
    }
}
void read_paths(const string &file){
    ifstream in(file);
    if(!in) throw runtime_error("missing paths");
    for(int j=1;j<=N;j++){
        Path &q=p[j]; int n;
        in>>q.id>>q.src>>q.init>>n;
        if(!in||q.id!=j) throw runtime_error("invalid input");
        q.first=cells.size();
        for(int seg=0;seg<n;seg++){
            int arc; double len,r,alpha,t; Pt a,b,c;
            in>>arc>>len>>a.x>>a.y>>b.x>>b.y>>c.x>>c.y>>r>>alpha>>t;
            auto at=[&](double u){
                if(!arc)return a+(b-a)*(u/len);
                double ang=alpha+t*u/len;
                return c+Pt{r*cos(ang),r*sin(ang)};
            };
            for(int k=0;k*step<len-1e-9;k++){
                int run=arc?0:int(floor(len/step+1e-10))-k;
                cells.push_back({at(k*step),at(min(len,(k+1)*step)),j,seg,run,k*step});
                cells.back().weight=arc?12.f:(min(k*step,len-k*step)<3?3.f:1.f);
            }
        }
        q.n=cells.size()-q.first;
    }
    // Index by chord midpoint. Width accommodates both half-chords and the gap.
    double bin=step+.11;
    int w=int(150/bin)+6;
    vector<vector<int>> buckets(w*w);
    size_t pairs=0;
    for(int i=0;i<int(cells.size());i++){
        Cell &x=cells[i];
        Pt mid=(x.a+x.b)*.5;
        int key=(int(mid.x/bin)+2)*w+int(mid.y/bin)+2;
        for(int dx=-1;dx<=1;dx++) for(int dy=-1;dy<=1;dy++)
            for(int k:buckets[key+dx*w+dy]) if(cells[k].id!=x.id && touch(x,cells[k])){
                x.adj.push_back(k); cells[k].adj.push_back(i); pairs++;
            }
        buckets[key].push_back(i);
    }
    cout<<cells.size()<<" cells, "<<pairs<<" proximity edges"<<endl;
}
void assign(Path &q,vector<Jump> js){
    q.jumps=std::move(js);
    int last=0,z=q.src;
    for(auto m:q.jumps){
        for(;last<m.i;last++) q.cell(last).mask=1u<<z;
        auto &r=ramp[z][m.to];
        if(m.from!=z||!r.n||last!=m.i||q.cell(last).run<r.n) throw runtime_error("bad jump");
        for(unsigned mask:r.mask) q.cell(last++).mask=mask;
        z=m.to;
    }
    if(z!=q.src) throw runtime_error("wrong end height");
    for(;last<q.n;last++) q.cell(last).mask=1u<<z;
    q.base=q.jumps.empty()?z:q.jumps.front().to;
}
void save(const string &file){
    ofstream out(file); out<<setprecision(15);
    for(int j=1;j<=N;j++){
        Path &q=p[j];
        out<<j;
        for(auto m:q.jumps){
            Cell &c=q.cell(m.i);
            out<<" "<<c.seg<<" "<<c.u+ramp[m.from][m.to].pad<<" "<<m.to;
        }
        out<<"\n";
    }
}
mt19937 gen;
float rand01(){return float(gen())/float(gen.max());}
float bias=.0f,rigid=1,history=.35f;
// Projected-length propagation is constant at fixed XY. These are the extra
// dB per S-bend including the added propagation, from the archived model.
constexpr double db[D+1]={0,.058991945351033054,.04167953726893043,.07021454183783375,
    .1386125017648755,.05837229516330585,.12782343549847314,.0815677926734555,
    .08302704017646642,.12861838629368666};
bool polishing=false;
double jump_fee=0;
struct Prev {short z,di;};
struct Solver{
    vector<Row> prefix,dp;
    vector<array<Prev,Z>> prev;
    vector<Jump> js;
    int n;
    float best;
    float via=.07f;
    void price(Path &q,float congestion){
        n=q.n;
        dp.resize(n+1);prev.resize(n+1);prefix.resize(n+1);
        prefix[0].fill(0);
        for(int i=0;i<n;i++){
            Cell &c=q.cell(i);
            Row &dst=prefix[i+1];
            for(int k=0;k<Z;k++){
                float v=0;
                if(bias>0){
                    if((q.src==7)!=(k<9))v+=bias;
                    if(c.run>0&&((abs(c.a.x-c.b.x)<.01)!=(k%2==0)))v+=bias*.4f;
                }
                dst[k]=prefix[i][k]+c.hist[k]+v;
            }
            for(int j:c.adj){
                unsigned bits=cells[j].mask;
                float w=congestion*(1+rigid*(cells[j].weight-1));
                while(bits){int z=__builtin_ctz(bits);bits&=bits-1;dst[z]+=w;}
            }
        }
    }
    inline float cost(int i,int a,int b,const Ramp &r){
        float v=polishing?float(db[abs(b-a)]+jump_fee):via*(1+.12f*abs(b-a));
        for(int k=max(min(a,b)-1,0);k<=min(max(a,b)+1,Z-1);k++)
            if(r.hi[k])v+=prefix[i+r.hi[k]][k]-prefix[i+r.lo[k]][k];
        return v;
    }
    // For base A the possible layer graph is a star. A walk from the
    // interface back to itself is necessarily I,A,(B,A)*,I or all I.
    void solve(Path &q,int a){
        const int src=q.src;
        if(a==src||abs(a-src)>D)return;
        int low=max(a-D,0), high=min(a+D,Z-1);
        for(int i=0;i<=n;i++)dp[i].fill(INF);
        dp[0][src]=0;
        for(int i=0;i<n;i++){
            auto &now=dp[i];
            if(q.cell(i).run>=ramp[0][1].n){
                for(int b=low;b<=high;b++) if(b!=a){
                    auto &ab=ramp[a][b],&ba=ramp[b][a];
                    if(ab.n>q.cell(i).run)continue;
                    int h=i+ab.n;
                    if(now[b]+via<min(best,dp[h][a])){
                        float val=now[b]+cost(i,b,a,ba);
                        if(val<dp[h][a])dp[h][a]=val,prev[h][a]={short(b),short(ba.n)};
                    }
                    if(now[a]+via<min(best,dp[h][b])){
                        float val=now[a]+cost(i,a,b,ab);
                        if(val<dp[h][b])dp[h][b]=val,prev[h][b]={short(a),short(ab.n)};
                    }
                }
            }
            for(int k=low;k<=high;k++){
                float v=now[k]+(prefix[i+1][k]-prefix[i][k]);
                if(v<dp[i+1][k]) dp[i+1][k]=v,prev[i+1][k]={short(k),1};
            }
        }
        if(dp[n][src]<best){
            best=dp[n][src];js.clear();
            int z=src;
            for(int i=n;i>0;){
                auto m=prev[i][z];
                i-=m.di;
                if(z!=m.z)js.push_back({i,m.z,z});
                z=m.z;
            }
            reverse(js.begin(),js.end());
        }
    }
    void route(Path &q,float cong,int mode){
        price(q,cong);
        best=prefix[n][q.src];js.clear();
        int seed=mode==0?q.init:q.base;
        if(mode==0&&seed!=q.src){
            best=INF;
            solve(q,seed);
        }else{
            solve(q,seed);
            if(mode!=0) for(int k=0;k<Z;k++)if(k!=seed)solve(q,k);
        }
        assign(q,js);
    }
} solver;
// Checkpoints contain only straight primitive positions and destination levels.
// Recompute the occupied intervals on import, including both ramp shoulders.
void restore(const string &file){
    ifstream in(file);
    string line;
    for(int j=1;j<=N;j++){
        Path &q=p[j];
        if(!getline(in,line))throw runtime_error("short checkpoint");
        istringstream row(line);
        int id,seg,to,z=q.src;
        double s;
        if(!(row>>id)||id!=j)throw runtime_error("route order");
        vector<Jump> js;
        while(row>>seg>>s>>to){
            if(to<0||to>=Z||z==to||abs(z-to)>D)throw runtime_error("height");
            int i=0;
            while(i<q.n&&q.cell(i).seg!=seg)++i;
            i+=int(round((s-ramp[z][to].pad)/step));
            if(i<0||i>=q.n||q.cell(i).seg!=seg||abs(q.cell(i).u+ramp[z][to].pad-s)>1e-7)
                throw runtime_error("wrong input or grid step");
            js.push_back({i,z,to});z=to;
        }
        assign(q,js);
    }
}
int conflicts(Path &q){
    int n=0;
    for(int i=0;i<q.n;i++){
        auto &c=q.cell(i);
        for(int k:c.adj)if(cells[k].mask&c.mask)++n;
    }
    return n;
}
double extra(const vector<Jump>&js){
    double d=0;
    for(auto m:js)d+=db[abs(m.to-m.from)]+jump_fee;
    return d;
}
void polish(vector<int> order,int passes,const string &file){
    polishing=true; rigid=0;bias=0;solver.via=.04;
    for(int j:order)if(conflicts(p[j]))throw runtime_error("not a zero checkpoint");
    for(int i=1;i<=passes;i++){
        shuffle(order.begin(),order.end(),gen);
        int jumps=0,improved=0;double loss=0;
        for(int j:order){
            Path &q=p[j];auto old=q.jumps;
            solver.route(q,32.f,1);
            if(conflicts(q)||extra(q.jumps)>extra(old)+1.e-9)assign(q,old);
            if(extra(q.jumps)<extra(old)-1.e-9)++improved;
            jumps+=q.jumps.size();
            loss+=extra(q.jumps)-jump_fee*q.jumps.size();
        }
        cout<<i<<" improved "<<improved<<" jumps "<<jumps<<" extra dB/channel "<<loss/N<<endl;
        if(!improved)break;
    }
    for(int j:order)if(conflicts(p[j]))throw runtime_error("post-pass conflict");
    save(file);
}
int main(int argc,char**argv){
    if(argc<4){cerr<<"weave paths.in solution.txt iterations [seed [cell_mm [margin [initial]]]]"<<endl;return 1;}
    int rounds=atoi(argv[3]);gen.seed(argc>4?atoi(argv[4]):37);
    if(argc>5)step=atof(argv[5]);
    if(argc>6)margin=atof(argv[6]);
    int init=argc>7?atoi(argv[7]):0;
    if(argc>8)rigid=atof(argv[8]);
    if(argc>9)history=atof(argv[9]);
    float style=argc>10?atof(argv[10]):.001;
    double factor=argc>11?atof(argv[11]):1.;
    for(int a=0;a<Z;a++)for(int b=0;b<Z;b++)if(a!=b&&abs(a-b)<=D)init_ramp(a,b);
    read_paths(argv[1]);
    vector<int> order;
    for(int j=1;j<=N;j++)order.push_back(j);
    if(argc>=10&&string(argv[7])=="polish"){
        restore(argv[8]);jump_fee=atof(argv[9]);
        polish(order,rounds,argv[2]);
        return 0;
    }
    shuffle(order.begin(),order.end(),gen);
    float record=INF;
    for(int it=0;it<=rounds;it++){
        shuffle(order.begin(),order.end(),gen);
        bias=style/(1+it*.3f);
        for(int j:order){
            solver.via=.045f*(.7f+.6f*rand01())*factor;
            solver.route(p[j],(1.f+min(it*.015f,3.f))*(.45f+1.1f*rand01()),it?1:init);
        }
        order.clear();
        vector<int> hot(N+1);
        int cnt=0,njump=0;
        set<pair<int,int>> pairs;
        for(int j=1;j<=N;j++){
            Path &q=p[j];njump+=q.jumps.size();
            for(int i=0;i<q.n;i++){
                Cell &c=q.cell(i);
                for(int k:c.adj) if(cells[k].id>j){
                    auto &d=cells[k]; unsigned mask=c.mask&d.mask;
                    if(mask){
                        ++cnt; ++hot[j]; ++hot[d.id]; pairs.insert({j,d.id});
                        while(mask){
                            int z=__builtin_ctz(mask);mask&=mask-1;
                            c.hist[z]+=history*(1+rigid*(d.weight-1));d.hist[z]+=history*(1+rigid*(c.weight-1));
                        }
                    }
                }
            }
        }
        for(int j=1;j<=N;j++)if(hot[j]||rand01()<min(.07,.001*pairs.size()))order.push_back(j);
        float score=cnt+3*pairs.size()+njump*.00001;
        if(score<record){
            record=score;save(argv[2]);
            ofstream diag(string(argv[2])+".conflicts");
            for(auto [a,b]:pairs)diag<<a<<" "<<b<<"\n";
        }
        cout<<it<<" reroute "<<order.size()<<" conflicts "<<pairs.size()<<" cells "<<cnt<<" jumps "<<njump<<" best "<<record<<endl;
        if(cnt==0)return 0;
    }
    return 2;
}
