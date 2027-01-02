// Height scheduling on tangent-connected, fixed planar paths.
// A cell covers a whole subarc or subsegment, not a point sample.
#define NOMINMAX
#include <windows.h>
#include <tuple>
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
    int device=0; // 0 planar, positive = head of rigid elevation-turn, -1 interior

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
    int key=0, family=0; double arc_length=0;
    bool tilted=false;
    Cell &cell(int i) {return cells[first+i];}
} p[N+1];
vector<Path> alternatives[N+1];
struct Device { int dz=0; vector<array<unsigned,Z>> masks; };
vector<Device> devices(1);
long long nDP=0, nEval=0, rerouted=0;
int iteration=0,phase=0;
ofstream trace,probes,selected;
double timerStart,limitSeconds;
double secs(){LARGE_INTEGER t,f;QueryPerformanceFrequency(&f);QueryPerformanceCounter(&t);return double(t.QuadPart)/double(f.QuadPart)-timerStart;}
bool expired(){return secs()>=limitSeconds-.5;}
double add_length(int dz){
    double h=abs(dz)*.05;
    return 30*acos(1-h/30)-sqrt(h*(60-h));
}
void device_block(Path&q,int seg,istream &in){
    int dz,n;in>>dz>>n;
    if(!in||!dz||abs(dz)>D||n<2||n>2000||q.tilted)throw runtime_error("device input");
    q.tilted=true;Device d;d.dz=dz;
    for(int j=0;j<n;j++){
        Pt a,b;double lo,hi;
        in>>a.x>>a.y>>b.x>>b.y>>lo>>hi;
        if(!in||lo>hi+1.e-8||lo<min(0,dz)-1.e-6||hi>max(0,dz)+1.e-6)throw runtime_error("tilted arc range");
        Cell c{a,b,q.id,seg,0,0.};c.device=j==0?int(devices.size()):-1;c.weight=12.f;
        cells.push_back(c);
        array<unsigned,Z> bands{};
        for(int start=0;start<Z;start++)
            for(int k=0;k<Z;k++)if(k>start+lo-1-margin&&k<start+hi+1+margin)bands[start]|=1u<<k;
        d.masks.push_back(bands);
    }
    devices.push_back(std::move(d));
}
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
    cells.reserve(2100000);
    for(int j=1;;j++){
        int id,src,initial,n;in>>ws;
        if(j>N&&in.eof())break;
        in>>id>>src>>initial>>n;
        if(!in||id<1||id>N||(j<=N&&id!=j)||n<1||src<0||src>=Z||initial<0||initial>=Z)
            throw runtime_error("invalid input");
        if(j>N)alternatives[id].emplace_back();
        Path &q=j<=N?p[id]:alternatives[id].back();
        q.id=id;q.src=src;q.init=initial;q.base=src;
        if(j>N){
            q.key=int(alternatives[id].size());in>>q.family;
            if(src!=p[id].src||initial!=p[id].init||!(q.family==1||q.family==2||q.family==4))
                throw runtime_error("mixed inputs");
        }
        q.first=cells.size();
        for(int seg=0;seg<n;seg++){
            int arc; double len,r,alpha,t; Pt a,b,c;
            in>>arc>>len;
            if(!in||len<=0)throw runtime_error("bad element");
            q.arc_length+=len;
            if(arc==2){device_block(q,seg,in);continue;}
            in>>a.x>>a.y>>b.x>>b.y>>c.x>>c.y>>r>>alpha>>t;
            if(!in||(arc!=0&&arc!=1))throw runtime_error("bad projection");
            auto at=[&](double u){
                if(!arc)return a+(b-a)*(u/len);
                double ang=alpha+t*u/len;
                return c+Pt{r*cos(ang),r*sin(ang)};
            };
            for(int k=0;k*step<len-1e-9;k++){
                int run=arc?0:int(floor(len/step+1e-10))-k;
                cells.push_back({at(k*step),at(min(len,(k+1)*step)),id,seg,run,k*step});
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
        if(last<q.n && q.cell(last).device>0){
            const auto &d=devices[q.cell(last).device];
            if(m.from!=z||z+d.dz!=m.to||m.i!=last)throw runtime_error("missed skew");
            for(const auto& row:d.masks)q.cell(last++).mask=row[z];
            z=m.to;continue;
        }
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
    ofstream out(file),keys(file+".keys"); out<<setprecision(15); 
    if(!out||!keys)throw runtime_error("snapshot open");
    for(int j=1;j<=N;j++){
        Path &q=p[j];
        keys<<j<<" "<<q.key<<" "<<q.family<<"\n";out<<j;
        for(auto m:q.jumps){
            Cell &c=q.cell(m.i);
            out<<" "<<c.seg<<" "<<(c.device>0?0.:c.u+ramp[m.from][m.to].pad)<<" "<<m.to;
        }
        out<<"\n";
    }
}
mt19937 gen;
float rand01(){return float(gen())/float(gen.max());}
float bias=.0f,rigid=1,history=.35f;
// All search phases are loss-free. Phase 1 reduces jumps. Phase 2 adds exact arc excess length.
bool polishing=false;
double jump_cost(int dz){return 1.+(phase==2?.001*add_length(dz):0.);}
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
        float v=polishing?float(jump_cost(b-a)):via*(1+.12f*abs(b-a));
        for(int k=max(min(a,b)-1,0);k<=min(max(a,b)+1,Z-1);k++)
            if(r.hi[k])v+=prefix[i+r.hi[k]][k]-prefix[i+r.lo[k]][k];
        return v;
    }
    // For base A the possible layer graph is a star. A walk from the
    // interface back to itself is necessarily I,A,(B,A)*,I or all I.
    void solve(Path &q,int a){
        const int src=q.src;
        if(a==src||abs(a-src)>D)return;
        ++nDP;
        int low=max(a-D,0), high=min(a+D,Z-1);
        for(int i=0;i<=n;i++)dp[i].fill(INF);
        dp[0][src]=0;
        for(int i=0;i<n;i++){
            auto &now=dp[i];
            // A rigid device is an additional mandatory star edge. Its full occupied bands are priced.
            if(q.cell(i).device<0)continue;
            if(q.cell(i).device>0){
                auto &d=devices[q.cell(i).device];
                int h=i+int(d.masks.size());
                for(int b=low;b<=high;b++){
                    int to=b+d.dz;
                    if(to<low||to>high||(a!=b&&a!=to)||now[b]>=best)continue;
                    float v=now[b]+(polishing?1.f:via*(1+.12f*abs(d.dz)));
                    for(int t=0;t<h-i;t++){
                        unsigned bits=d.masks[t][b];
                        while(bits){int k=__builtin_ctz(bits);bits&=bits-1;v+=prefix[i+t+1][k]-prefix[i+t][k];}
                    }
                    if(v<dp[h][to])dp[h][to]=v,prev[h][to]={short(b),short(h-i)};
                }
                continue;
            }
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
    bool route(Path &q,float cong,int mode){
        ++nEval;long long startCalls=nDP;
        price(q,cong);
        best=q.tilted?INF:prefix[n][q.src];js.clear();
        int seed=mode==0?q.init:q.base;
        if(mode==0&&seed!=q.src){
            best=INF;
            solve(q,seed);
        }else{
            solve(q,seed);
            if(mode!=0) for(int k=0;k<Z;k++)if(k!=seed)solve(q,k);
        }
        bool success=best<INF*.5f;
        probes<<nEval<<","<<phase<<","<<iteration<<","<<q.id<<","<<q.key<<","<<q.family<<","<<mode<<","<<q.init<<","<<(nDP-startCalls)<<","<<success<<","<<(success?int(js.size()):-1)<<","<<best<<"\n";
        if(!success)return false;
        assign(q,js);return true;
    }
} solver;
// Only a newly calculated plan may be installed. There is no archived-checkpoint reader.
void unmask(Path &q){for(int k=0;k<q.n;k++)q.cell(k).mask=0;}
double actual(Path&q){
    double L=q.arc_length;
    for(auto j:q.jumps)if(!q.cell(j.i).device)L+=add_length(j.to-j.from);
    return L;
}
void first_choice(int id,float congestion,int init){
    auto &q=p[id];
    if(!solver.route(q,congestion,init))throw runtime_error("no basic star");
    auto rank=make_tuple(solver.best,q.jumps.size(),actual(q));
    for(auto &alt:alternatives[id]){
        if(!solver.route(alt,congestion,init))continue;
        auto score=make_tuple(solver.best,alt.jumps.size(),actual(alt));
        if(score<rank){unmask(q);rank=score;q=std::move(alt);}
        else unmask(alt);
    }
    selected<<id<<","<<q.key<<","<<q.family<<","<<q.init<<","<<q.base<<","<<q.jumps.size()<<","<<q.arc_length<<"\n";
}
void prune(){
    for(int id=1;id<=N;++id){
        Path &q=p[id];
        for(int k=0;k<q.n;++k){
            auto &c=q.cell(k);if(!c.mask)throw runtime_error("unrouted cell");
            c.adj.erase(remove_if(c.adj.begin(),c.adj.end(),[](int i){return !cells[i].mask;}),c.adj.end());
        }
    }
    for(auto &c:cells)if(!c.mask)vector<int>().swap(c.adj);
}
int conflicts(Path &q){
    int n=0;
    for(int i=0;i<q.n;i++){
        auto &c=q.cell(i);
        for(int k:c.adj)if(cells[k].mask&c.mask)++n;
    }
    return n;
}
void report(string tag,int it,int count,int pairs,int bad,int revisited){
    int n=0;double L=0.;
    for(int k=1;k<=N;k++){n+=p[k].jumps.size();L+=actual(p[k]);}
    trace<<tag<<","<<it<<","<<setprecision(15)<<secs()<<","<<nDP<<","<<nEval<<","<<N-bad<<","<<bad<<","<<pairs<<","<<count<<","<<revisited<<","<<rerouted<<","<<n<<","<<L/1000<<endl;
}
void polish(vector<int> order,int passes,int stage){
    phase=stage;polishing=true;rigid=0;bias=0;solver.via=0.;
    gen.seed(11);
    for(int j:order){
        if(conflicts(p[j]))throw runtime_error("not a zero checkpoint");
        for(int k=0;k<p[j].n;k++)for(auto &v:p[j].cell(k).hist)v=0.f;
    }
    for(int i=1;i<=passes&&!expired();i++){
        iteration=i;shuffle(order.begin(),order.end(),gen);
        int improved=0,visited=0;
        for(int j:order){
            if(expired())break;
            auto &q=p[j];auto old=q.jumps;double before=actual(q);
            if(!solver.route(q,32.f,1))throw runtime_error("lost complete path");
            double after=actual(q);
            bool better=q.jumps.size()<old.size() || (q.jumps.size()==old.size() && stage==2 && after<before-1e-9);
            if(conflicts(q)||!better)assign(q,old);else ++improved;
            ++visited;
        }
        report(stage==1?"reduce":"length",i,0,0,0,visited);
        cout<<"phase "<<stage<<" pass "<<i<<" improved "<<improved<<endl;
        if(!improved)break;
    }
    for(int j:order)if(conflicts(p[j]))throw runtime_error("post-pass conflict");
    save(stage==1?"reduce.moves":"optimized.moves");
}
int main(int argc,char**argv){
    if(argc!=12||!getenv("START_QPC")||!getenv("TIME_LIMIT"))return 1;
    timerStart=stod(getenv("START_QPC"));limitSeconds=stod(getenv("TIME_LIMIT"));
    ios::sync_with_stdio(false);
    trace.open("progress.csv");probes.open("evaluations.csv");selected.open("selected.csv");
    trace<<"stage,iteration,elapsed_s,dp_calls,candidate_evaluations,uncontested,pending,conflict_pairs,conflict_cells,revisited,reroutes_total,transitions_all,length_all_m\n";
    probes<<"call,phase,iteration,route_id,key,family,mode,init,star_dp,valid_schedule,transitions,score\n";
    selected<<"route_id,key,family,initial_label,initial_main,initial_transitions,projected_path_mm\n";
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
    // Read the requested label only on the first sweep. OFF uses all admissible stars.
    if(init!=0&&init!=1)throw runtime_error("initialization");
    for(int j:order)if(init&&p[j].init!=p[j].src)throw runtime_error("converted label in OFF arm");
    trace<<"ready,-1,"<<setprecision(15)<<secs()<<",0,0,0,1024,0,0,0,0,0,0"<<endl;
    shuffle(order.begin(),order.end(),gen);
    float record=INF;
    for(int it=0;it<=rounds;it++){
        shuffle(order.begin(),order.end(),gen);
        iteration=it;
        int revisited=it?int(order.size()):0;
        rerouted+=revisited;
        bias=style/(1+it*.3f);
        for(int j:order){
            solver.via=.045f*(.7f+.6f*rand01())*factor;
            float congestion=(1.f+min(it*.015f,3.f))*(.45f+1.1f*rand01());
            if(!it)first_choice(j,congestion,init);
            else if(!solver.route(p[j],congestion,1))throw runtime_error("star replan");
            if(expired()&&it)break;
        }
        if(!it)prune();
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
        int bad=0;
        for(int k=1;k<=N;k++)if(hot[k])++bad;
        report("weave",it,cnt,int(pairs.size()),bad,revisited);
        if(cnt==0){
            save("first_full.moves");
            vector<int> all;for(int k=1;k<=N;k++)all.push_back(k);
            polish(all,8,1);
            polish(all,9,2);
            save("final.moves");
            report("final",it,0,0,0,0);
            return 0;
        }
        if(it==rounds||expired()){
            save("final.moves");
            ofstream diag("final.moves.conflicts");
            for(auto [a,b]:pairs)diag<<a<<" "<<b<<"\n";
            report("final",it,cnt,int(pairs.size()),bad,0);
            return 2;
        }
    }
    return 2;
}
