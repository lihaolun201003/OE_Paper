// Unified 20-level routing kernel. Dynamic occupancy and longitudinal DP adapted
// from P0 search.cpp/bands.cpp. The only external inputs are generated curves,
// layer labels, explicit switches, and (for continuation) this run's moves.
#include "primitives.hpp"
#include <fstream>
#include <sstream>
#include <random>
#include <string>
#include <chrono>
#include <map>
#include <set>
#include <cstdint>
#include <tuple>
#include <cassert>
#include <limits>
using namespace std;
namespace unified {
constexpr int W=324;

struct Section{int dz=0;vector<Segment>s;};
struct Path{int family;vector<Section>s;double length=0;};
struct Jump{int seg,to;double u;};
struct Plan{int key=-1,n=0,dz=0;double length=0,bias=0;vector<Jump>moves;vector<int>contacts;};
struct Net{
    int src,assigned;bool locked=false;
    vector<Path>paths;array<vector<int>,5>by;
    vector<int>bins,peers;Plan now;
};
Net nets[N+1];
struct Atom{P a,b;int id;double lo,hi;int plane;int run;};
struct Line{P p,q;};
struct Bar3{double lo,hi;int id,mask,original;};
struct Event{int other,height;};
struct Tile{
    int seg,run,first,last,mask,mark,endmark;
    double offset,len,lo,hi;
    int delta=0,device=0;
};
struct Label{double cost;int from,di;};
vector<Atom> bins[W*W];vector<Line> lines;
vector<Tile> pieces;vector<Bar3> bars;vector<Event> events;
vector<array<Label,20>> dp;
mt19937 rng;
long long calls=0,ordinaryDP=0,forcedDP=0,accepted=0,committed=0,attempted=0,rollbacks=0,ejected=0,softHits=0,firstFixed=0;
long long proposed[5]{},feasible[5]{},admitted[5]{},kept[5]{},modeCalls[5]{};
long long recovery=0;
bool priceV=false;
double vert[10]{};
bool permit=false,canLift=true,moveXY=true,grouped=true;
int budget=0,attempts=35,seed=0;
double crossFee=.33,labelFee=.06,feeZ=.003,feeL=.008;
string dir,stage;
ofstream ledger,action,trace;
double rnd(){return double(rng())/4294967296.;}
int idx(P a,P b){return (4+int(a.x+b.x))*W+4+int(a.y+b.y);}
void ensure(bool ok,const string&s){if(!ok)throw runtime_error(s);}
template<class T>T get(istream &f){T x;f.read((char*)&x,sizeof(x));if(!f)throw runtime_error("truncated data");return x;}
void read_bank(string file,string labels,int mask){
    ifstream f(file,ios::binary);ifstream h(labels);
    ensure(get<int>(f)==24031&&get<int>(f)==N,"header");
    for(int i=1;i<=N;++i){
        auto&r=nets[i];int a=get<int>(f);r.src=get<int>(f);r.locked=get<int>(f);int n=get<int>(f);
        int j;h>>j>>r.assigned;
        ensure(h&&j==i&&a==i&&n>=0&&n<=512&&r.assigned>=0&&r.assigned<20,"labels");
        for(int k=0;k<n;k++){
            Path p;p.family=get<int>(f);int m=get<int>(f);
            ensure(p.family>=0&&p.family<5&&((r.locked&&p.family==0)||(mask&(1<<p.family)))&&m>0&&m<64,"gate");
            p.s.resize(m);
            for(auto &block:p.s){
                block.dz=get<int>(f);int nseg=get<int>(f);
                ensure(nseg>0&&nseg<30&&abs(block.dz)<=9,"component");block.s.resize(nseg);
                for(auto &s:block.s){
                    double q[10];f.read((char*)q,sizeof(q));
                    s.p={q[0],q[1],q[2]};s.q={q[3],q[4],q[5]};s.c={q[6],q[7],q[8]};s.angle=q[9];
                    P d=s.angle?s.p-s.c:s.p-s.q;
                    s.len=sqrt(d.sq()+d.z*d.z)*(s.angle?s.angle:1);
                    ensure(f&&s.len>1.e-8&&s.angle>=0&&s.angle<1.571,"invalid radius or length");
                    p.length+=s.len;
                }
            }
            r.by[p.family].push_back(k);r.paths.push_back(std::move(p));
        }
        if(r.by[0].empty()){
            ensure(!(mask&1)&&!r.locked,"missing common projection");
            // Non-conventional-only diagnostics may have no applicable projection.
            for(int j=0;j<n;j++)r.by[0].push_back(j);
        }
    }
    ensure(f.peek()==EOF,"extra data");
}
template<class F>void tiles(const Segment&s,F callback){
    int n=int(ceil(s.len/step-1.e-9));int whole=int(floor(s.len/step+1.e-10));P p=s.p;
    for(int i=0;i<n;++i){
        P q=i+1==n?s.q:s.at((i+1)*step/s.len);
        callback(p,q,i,s.angle?0:whole-i,min(step,s.len-i*step));p=q;
    }
}
void add(int id,P p,P q,double lo,double hi,int plane,int run=-1){
    int k=idx(p,q);ensure(k>W+1&&k<W*(W-1)-1,"out-of-bounds tile");
    bins[k].push_back({p,q,id,lo,hi,plane,run});nets[id].bins.push_back(k);
}
void erase_net(int id){
    Net &r=nets[id];
    for(int k:r.bins){
        auto &q=bins[k];int i=int(q.size())-1;
        while(i>=0&&q[i].id!=id)--i;
        ensure(i>=0,"stale index");q[i]=q.back();q.pop_back();
    }
    r.bins.clear();
    for(int other:r.peers){
        auto &v=nets[other].peers;auto it=find(v.begin(),v.end(),id);
        ensure(it!=v.end(),"stale crossing");*it=v.back();v.pop_back();
    }
    r.peers.clear();
}
void install(int id,const Plan &plan){
    Net&r=nets[id];ensure(r.bins.empty(),"duplicate install");
    r.now=plan;
    for(int j:plan.contacts){r.peers.push_back(j);nets[j].peers.push_back(id);}
    int z=r.src,used=0,k=-1;
    for(auto &block:r.paths.at(plan.key).s){
        ++k;
        if(block.dz){
            for(auto &s:block.s)tiles(s,[&](P a,P b,int,int,double){
                double l=z+min(a.z,b.z)*20,h=z+max(a.z,b.z)*20;
                int flat=(h-l<1.e-9&&abs(l-round(l))<1.e-7)?int(round(l)):-1;
                add(id,a,b,l,h,flat);
            });
            z+=block.dz;continue;
        }
        auto &s=block.s[0];int j=0,run=-1;
        tiles(s,[&](P a,P b,int i,int,double){
            if(used<int(plan.moves.size())&&plan.moves[used].seg==k){
                auto &m=plan.moves[used];auto &w=ramp[9+m.to-z];
                if(j>0||m.u<step*(i+1)){
                    auto bnd=w.levels[j];
                    int edge=j==0?z:(j==w.n-1?m.to:-1);
                    add(id,a,b,bnd.lo+z,bnd.hi+z,edge);
                    if(++j==w.n){z=m.to;++used;j=0;run=-1;}
                    return;
                }
            }
            if(permit&&!s.angle){
                if(run<0){run=int(lines.size());lines.push_back({a,b});}
                else lines[run].q=b;
            }
            add(id,a,b,z,z,z,run);
        });
    }
    ensure(z==r.src&&used==int(plan.moves.size()),"broken height schedule");
}
// The search only exempts transverse intersections of two straight flat runs.
// Curved crossings have no shortcut. Independent acceptance runs strict D56 on
// the full geometry. A transition always sees the original unexempted barriers.
bool transverse(const Segment&s,const Atom&t,int ti){
    const auto &v=lines[t.run];P u=s.q-s.p,w=v.q-v.p;
    double den=u.cross(w),lv=sqrt(w.sq()),sn=abs(den)/(s.len*lv);
    if(sn<.087155743)return false;
    double r=(v.p-s.p).cross(w)/den, h=(v.p-s.p).cross(u)/den;
    double gap=.081/sn+.004;
    if(min(r,1-r)*s.len<gap||min(h,1-h)*lv<gap)return false;
    // Count once even at cell junctions using half-open arclength intervals.
    double c=r*s.len;
    if(c>=ti*step-1e-9&&c<(ti+1)*step-1e-9){
        double q=h*lv,x=(t.a-v.p).dot(w)/lv,y=(t.b-v.p).dot(w)/lv;
        if(q>=x-1e-9&&q<y-1e-9)events.push_back({t.id,t.plane});
    }
    return true;
}
void scan(int id,int seg,const Segment&s,P a,P b,int i,int run,double len,bool special){
    int pos=idx(a,b),start=int(bars.size()),mask=0,ev=int(events.size());
    double mx=a.x+b.x,my=a.y+b.y,guard=step*step/59.+1e-7;
    ensure(pos>W+1&&pos<W*(W-1)-1,"scan bounds");
    for(int dx=-W;dx<=W;dx+=W)for(int dy=-1;dy<=1;++dy){
        for(const auto &t:bins[pos+dx+dy]){
            if(t.id==id)continue;
            if(abs(mx-t.a.x-t.b.x)>2*step+.165||abs(my-t.a.y-t.b.y)>2*step+.165)continue;
            if(max(min(a.x,b.x),min(t.a.x,t.b.x))>min(max(a.x,b.x),max(t.a.x,t.b.x))+.08+guard)continue;
            if(max(min(a.y,b.y),min(t.a.y,t.b.y))>min(max(a.y,b.y),max(t.a.y,t.b.y))+.08+guard)continue;
            double d=distance(a,b,t.a,t.b)-guard;
            if(d>=.08)continue;
            int original=t.plane<0?0:1<<t.plane;
            int blocked=original;double lo=1000,hi=-1000;
            if(d<.05){
                double dz=d<=0?1.:sqrt(1.-400*d*d);
                lo=t.lo-dz;hi=t.hi+dz;
                for(int z=max(0,int(floor(lo+1e-8))+1);z<20&&z<hi-1e-8;z++)blocked|=1<<z;
            }else if(!blocked)continue;
            if(permit&&!special&&!s.angle&&t.run>=0&&transverse(s,t,i))blocked&=~(1<<t.plane);
            mask|=blocked;
            bars.push_back({lo,hi,t.id,blocked,original});
        }
    }
    pieces.push_back({seg,run,start,int(bars.size()),mask,ev,int(events.size()),i*step,len,min(a.z,b.z)*20,max(a.z,b.z)*20});
}
void discretize(int id,Path&xy){
    pieces.clear();bars.clear();events.clear();int seg=0;
    for(auto&b:xy.s){
        int begin=pieces.size();
        for(auto &s:b.s)tiles(s,[&](P a,P q,int i,int run,double len){
            scan(id,seg,s,a,q,i,b.dz?0:run,len,b.dz!=0);
        });
        if(b.dz){
            pieces[begin].delta=b.dz;pieces[begin].device=int(pieces.size())-begin;
            for(int k=begin+1;k<int(pieces.size());k++)pieces[k].device=-1;
        }
        seg++;
    }
}
array<int,N+1>marks{};int serial=0;
void capture(vector<int>&hit,int id){if(marks[id]!=serial){marks[id]=serial;hit.push_back(id);}}
bool clash(const Tile&c,double lo,double hi,int flat,vector<int>*h=nullptr){
    bool has=false;int pad=flat<0?0:1<<flat;
    for(int p=c.first;p<c.last;++p){
        auto&t=bars[p];
        if((t.original&pad)||(hi>t.lo+1.e-9&&lo<t.hi-1.e-9)){
            if(!h)return true;
            capture(*h,t.id);has=true;
        }
    }
    return has;
}
bool vertical(int i,int a,int b,int pos,vector<int>*h=nullptr){
    auto&w=ramp[9+b-a];auto &u=w.levels[pos];
    return clash(pieces[i+pos],u.lo+a,u.hi+a,pos==0?a:pos==w.n-1?b:-1,h);
}
bool spatial(int i,int a,int j,vector<int>*h=nullptr){
    auto&u=pieces[i+j];double lo=u.lo+a,hi=u.hi+a;
    int z=(hi-lo<1e-9&&abs(lo-round(lo))<1e-7)?int(round(lo)):-1;
    return clash(u,lo,hi,z,h);
}
int need(int dz){return (abs(dz)+8)/9;}
double base(const Plan&p){return p.n+feeZ*p.dz+feeL*p.length;}
int n_cross(const Tile&t,int a){int n=0;for(int x=t.mark;x<t.endmark;x++)n+=events[x].height==a;return n;}
void snapshot(const string&name){
    ofstream f(dir+"/"+name);f<<setprecision(16);
    for(int i=1;i<=N;i++)if(!nets[i].bins.empty()){
        auto&p=nets[i].now;f<<i<<" "<<p.key;
        for(auto&j:p.moves)f<<" "<<j.seg<<" "<<j.u<<" "<<j.to;
        f<<"\n";
    }
    ensure(bool(f),"write checkpoint");
}

// Mode 1: assigned, fixed body, one entry and exit. Mode 2: best fixed
// body. Mode 0: unrestricted longitudinal DP, mode 3: at most two moves.
bool propose(int id,int k,Plan &out,vector<int>&hit,double price,double cap,int mode,double bias){
    auto&r=nets[id];auto&xy=r.paths.at(k);int src=r.src;int fam=xy.family;
    calls++;proposed[fam]++;modeCalls[mode]++;
    if(fam==2||fam==3)forcedDP++;else ordinaryDP++;
    discretize(id,xy);
    int n=pieces.size();dp.resize(n+1);
    for(auto&row:dp)for(auto&t:row)t.cost=cap;
    dp[0][src]={0.,0,0};
    bool fixed=mode==1||mode==2;int last=xy.s.size()-1;
    if(mode==3)cap=min(cap,2.99);
    double pen=bias/xy.length;
    for(int i=0;i<n;i++){
        auto&c=pieces[i];if(c.device<0)continue;
        bool middle=last?c.seg>0&&c.seg<last:i==n/2;
        for(int a=0;a<20;a++){
            auto f=dp[i][a];if(f.cost>=cap)continue;
            if(mode==1&&middle&&a!=r.assigned)continue;
            if(c.device){
                if(fixed)continue;
                int b=a+c.delta;if(b<0||b>=20)continue;
                double next=f.cost+1+feeZ*abs(c.delta);
                auto&q=dp[i+c.device][b];
                if(next>=q.cost||next+need(b-src)>=cap)continue;
                bool ok=true;
                for(int j=0;j<c.device;j++)if(spatial(i,a,j)){
                    if(!price||(next+=price)>=q.cost){ok=false;break;}
                }
                if(ok&&next<q.cost)q={next,a,c.device};
                continue;
            }
            double stay=f.cost+(a==r.assigned?0.:pen*c.len);
            if(c.mask&(1<<a))stay=price?stay+price:cap;
            if(permit&&c.mark!=c.endmark)stay+=crossFee*n_cross(c,a);
            if(stay<dp[i+1][a].cost)dp[i+1][a]={stay,a,1};
            if(!canLift||c.run<ramp[10].n||f.cost+1>=cap)continue;
            if(fixed&&c.seg!=0&&c.seg!=last)continue;
            bool atEntry=last?c.seg==0:i<n/2;
            if(fixed&&((atEntry&&a!=src)||(!atEntry&&a==src)))continue;
            int lo=max(0,a-9),hi=min(19,a+9);
            if(fixed&&atEntry&&mode==1)lo=hi=r.assigned;
            else if((fixed&&!atEntry)||f.cost+2>=cap){
                if(abs(src-a)>9)continue;
                lo=hi=src;
            }
            for(int b=lo;b<=hi;b++){
                if(a==b||abs(b-a)>9)continue;
                auto &w=ramp[9+b-a];if(w.n>c.run)continue;
                if(fixed&&!last&&atEntry&&i+w.n>n/2)continue;
                double next=f.cost+1+feeZ*abs(b-a)+feeL*w.extra+(priceV?.25*vert[abs(b-a)]:0.);
                if(next+need(b-src)>=cap)continue;
                auto &t=dp[i+w.n][b];if(next>=t.cost)continue;
                bool ok=true;
                for(int j=0;j<w.n;j++)if(vertical(i,a,b,j)){
                    if(!price||(next+=price)>=t.cost){ok=false;break;}
                }
                if(ok&&next<t.cost)t={next,a,w.n};
            }
        }
    }
    if(dp[n][src].cost>=cap)return false;
    hit.clear();++serial;out=Plan();out.key=k;out.length=xy.length;
    int z=src;
    for(int i=n;i>0;){
        auto f=dp[i][z];i-=f.di;auto&c=pieces.at(i);
        if(c.device){
            ensure(f.di==c.device&&z-f.from==c.delta,"device backtrace");
            if(price)for(int j=0;j<c.device;j++)spatial(i,f.from,j,&hit);
            ++out.n;out.dz+=abs(c.delta);
        }else if(z==f.from){
            if(price&&(c.mask&(1<<z)))for(int j=c.first;j<c.last;j++)if(bars[j].mask&(1<<z))capture(hit,bars[j].id);
            if(permit)for(int j=c.mark;j<c.endmark;j++)if(events[j].height==z)out.contacts.push_back(events[j].other);
            if(z==r.assigned)out.bias+=c.len;
        }else{
            auto &w=ramp[9+z-f.from];
            out.moves.push_back({c.seg,z,c.offset+w.pad});out.length+=w.extra;
            if(price)for(int j=0;j<w.n;j++)vertical(i,f.from,z,j,&hit);
            out.n++;out.dz+=abs(z-f.from);
        }
        z=f.from;
    }
    reverse(out.moves.begin(),out.moves.end());
    feasible[fam]++;
    return true;
}
void restore(const string&path){
    ensure(!permit||stage=="window","restore scope");
    ifstream f(path);string row;int n=0;
    while(getline(f,row)){
        istringstream s(row);int i,k;s>>i>>k;
        ensure(s&&i==++n&&k>=0,"checkpoint sequence");
        Net&r=nets[i];auto&xy=r.paths.at(k);
        Plan p;p.key=k;p.length=xy.length;int a=r.src;
        int seg,b;double u;
        while(s>>seg>>u>>b)p.moves.push_back({seg,b,u});
        for(int j=0;j<int(xy.s.size());++j){
            if(xy.s[j].dz){p.n++;p.dz+=abs(xy.s[j].dz);a+=xy.s[j].dz;}
            for(auto&m:p.moves)if(m.seg==j){
                ensure(m.to!=a&&abs(m.to-a)<=9,"rise");p.n++;p.dz+=abs(m.to-a);
                p.length+=ramp[9+m.to-a].extra;a=m.to;
            }
        }
        install(i,p);
    }
    ensure(n==N,"checkpoint incomplete");
}
void stats(const string&tag,int j){
    int n=0,m=0,ev=0,trav=0;double len=0,bias=0;
    for(int i=1;i<=N;i++)if(!nets[i].bins.empty()){
        auto&r=nets[i];n++;m+=r.now.n;len+=r.now.length;ev+=r.peers.size();trav+=r.now.dz;bias+=r.now.bias;
    }
    trace<<tag<<","<<j<<","<<calls<<","<<n<<","<<ev/2<<","<<m<<","<<trav*.05<<","<<setprecision(13)<<len<<","<<bias<<","<<ejected<<","<<accepted<<","<<committed<<","<<rollbacks<<endl;
    cout<<tag<<" "<<j<<" calls "<<calls<<" routed "<<n<<" events "<<ev/2<<" lifts "<<m<<" len "<<len<<" accepted "<<accepted<<" joint "<<committed<<endl;
}
void account(int id,const Plan&p){
    ++admitted[nets[id].paths[p.key].family];
}
bool probe(int i,int k,Plan&p,vector<int>&h,double price,double budget_,int mode,double bias,int leader){
    bool ok=propose(i,k,p,h,price,budget_,mode,bias);
    ledger<<calls<<","<<leader<<","<<i<<","<<k<<","<<nets[i].paths[k].family<<","<<mode<<","<<nets[i].assigned<<","<<bias<<","<<price<<","<<ok<<","<<(ok?p.n:-1)<<","<<(ok?int(h.size()):-1)<<","<<(ok?int(p.contacts.size()):-1)<<"\n";
    return ok;
}
void put(int i,const Plan&p){install(i,p);account(i,p);}
int ordinary(int i,int t,int round){
    auto&keys=nets[i].by[0];int k=keys.size();
    if(t==0&&round<3)return keys[0];
    if(k==1)return keys[0];
    if(t==1||t==4)return keys[1+rng()%min(16,k-1)];
    if(k>17)return keys[17+rng()%(k-17)];
    return keys[rng()%k];
}
// Before the board fills, offer equal numbers of ordinary/optional slots.
// Counter-based ticketing does not consume the insertion-order stream.
int window_key(int id,int fam,int replica){
    auto&r=nets[id];
    uint32_t u=uint32_t(seed)*747796405u+uint32_t(id)*2891336453u+uint32_t(replica)*306391u+uint32_t(fam)*19716407u;
    u=((u>>16)^u)*0x7feb352du;u=((u>>15)^u)*0x846ca68bu;u^=u>>16;
    int key=r.by[fam].empty()?0:fam;
    auto&options=r.by[key];
    return options[u%options.size()];
}
bool initial_slots(int id,bool fixed,int replicas){
    Net&r=nets[id];Plan best;
    double value=1e10;
    vector<int>none;
    for(int j=0;j<=5*replicas;j++){
        int fam=j%5;
        int k=j?window_key(id,fam,j):0;
        Plan p;
        int mode=fixed?((fam==2||fam==3)?3:1):0;
        double bias=fixed?2.6:labelFee;
        if(!probe(id,k,p,none,0,fixed?1000.:4.85,mode,bias,id))continue;
        double off=1.-p.bias/p.length;
        double score=base(p)+bias*off+crossFee*p.contacts.size();
        if(score<value-1.e-9){value=score;best=p;}
    }
    if(best.key<0)return false;
    put(id,best);
    if(fixed&&best.moves.size()==2&&best.moves[0].to==r.assigned)++firstFixed;
    return true;
}
bool construct(bool fixedInitially,bool strictBody,int early){
    vector<int> missing;int lifted[N+1]{};
    for(int i=1;i<=N;i++){
        Net&r=nets[i];
        if(r.locked){Plan p;p.key=0;p.length=r.paths[0].length;put(i,p);}
        else missing.push_back(i);
    }
    for(int pass=0;pass<attempts&&!missing.empty();pass++){
        shuffle(missing.begin(),missing.end(),rng);vector<int> next;
        for(int id:missing){
            ensure(nets[id].bins.empty(),"double queue insertion");
            Plan p;vector<int>hit;
            bool done=false;
            if(nets[id].paths.empty()){next.push_back(id);continue;}
            if(!pass&&early&&initial_slots(id,fixedInitially,early))continue;
            if(fixedInitially){
                for(int t=0;t<4&&!done;t++){
                    int k=ordinary(id,t,pass);
                    if(probe(id,k,p,hit,0,1000.,1,0.,id)){
                        put(id,p);done=true;firstFixed++;
                    }
                }
                for(int t=0;t<3&&!done&&!strictBody;t++){
                    int k=ordinary(id,t,pass);
                    if(probe(id,k,p,hit,0,1000.,2,.6,id)){put(id,p);done=true;}
                }
                if(!done&&strictBody){next.push_back(id);continue;}
            }
            if(done)continue;
            if(fixedInitially)++recovery;
            for(int t=0;t<(pass?18:7);t++){
                int k=(t%3==1?window_key(id,4,pass*32+t):t%3==2?window_key(id,1,pass*32+t):ordinary(id,t,pass));
                double cap=permit?1000.:(t<3?2.95:(t<5?4.5:7.5));
                if(probe(id,k,p,hit,0,cap,0,labelFee,id)){put(id,p);done=true;break;}
            }
            if(done)continue;
            Plan best;vector<int> kick;double value=1e9;
            for(int t=0;t<(pass?24:5);t++){
                int k=(t%3==1?window_key(id,4,pass*32+t+101):t%3==2?window_key(id,1,pass*32+t+101):ordinary(id,t,pass));
                if(!probe(id,k,p,hit,.35+1.2*rnd(),permit?60.:13.,0,labelFee,id))continue;
                double score=.14*p.n+.004*p.dz+.5*rnd();
                for(int j:hit)score+=nets[j].locked?1e10:1.+lifted[j]*.8;
                if(score<value){best=p;kick=hit;value=score;}
                if(value<2.)break;
            }
            if(value>=1.e8){next.push_back(id);continue;}
            for(int j:kick){erase_net(j);next.push_back(j);++ejected;++lifted[j];}
            best.contacts.erase(remove_if(best.contacts.begin(),best.contacts.end(),[&](int j){return nets[j].bins.empty();}),best.contacts.end());
            put(id,best);
        }
        missing=next;stats("pack",pass);snapshot("pack.moves");
        if(strictBody)break;
    }
    ofstream missingLog(dir+"/missing.txt");for(int j:missing)missingLog<<j<<" ";
    return missing.empty();
}

int selectKey(int id,int ticket,int pass,int target){
    auto &r=nets[id];
    if(!moveXY)return r.now.key;
    int family=0;
    // Targeted trials are paired with ordinary alternatives whenever the
    // corresponding family is disabled or the local endpoint geometry does not fit.
    if(target<0){
        int coin=ticket%100;
        if(coin<18)return r.now.key;
        family=coin<39?0:coin<51?1:coin<62?2:coin<73?3:4;
    }else family=target;
    if(r.by[family].empty())family=0;
    const auto&keys=r.by[family];
    if(family==0&&ticket%3==0)return keys[(ticket/100)%min(size_t(17),keys.size())];
    return keys[(ticket/100+pass)%keys.size()];
}
void single(int id,int k){
    Net&r=nets[id];auto old=r.now;int oldCross=r.peers.size();
    auto fam=r.paths[k].family;int mode=3;
    Plan p;vector<int>none;
    if(!probe(id,k,p,none,0,1000.,mode,.55,id))return;
    int n=p.contacts.size();
    bool take=make_tuple(n,p.n,feeZ*p.dz+feeL*p.length+1e-7)<make_tuple(oldCross,old.n,feeZ*old.dz+feeL*old.length);
    if(take){
        erase_net(id);put(id,p);accepted++;
        action<<calls<<","<<id<<","<<fam<<",1,1,"<<old.n<<","<<p.n<<","<<oldCross<<","<<n<<",single\n";
    }
}
void transaction(int id,int k,double x,int alt,int pass){
    Plan prop;vector<int>hit;
    double price=grouped&&x<.5?.025+.27*x:0.;
    if(!probe(id,k,prop,hit,price,16.,0,0.,id))return;
    if(!hit.empty()){
        softHits++;
        ensure(grouped,"single-route transaction cannot remove peers");
        if(hit.size()>3||calls+int(hit.size())>budget)return;
        if(any_of(hit.begin(),hit.end(),[](int j){return nets[j].locked;}))return;
        sort(hit.begin(),hit.end());attempted++;
    }
    vector<int>ids={id};ids.insert(ids.end(),hit.begin(),hit.end());
    vector<Plan>saved;int before=0,after=prop.n;double a=0,b=base(prop);
    for(int j:ids){saved.push_back(nets[j].now);a+=base(nets[j].now);before+=nets[j].now.n;erase_net(j);}
    bool ok=true;install(id,prop);
    for(int j:hit){
        Plan p;vector<int>none;
        // First try keeping the displaced projection; when XY is enabled
        // the same paired ticket can select a different one.
        int repair=(alt%3==0)?selectKey(j,alt,pass,-1):nets[j].now.key;
        if(!probe(j,repair,p,none,0,16.,0,0.,id)){ok=false;break;}
        ensure(none.empty(),"blocking repair");install(j,p);after+=p.n;b+=base(p);
    }
    bool take=ok&&(after<before||(after==before&&b<a-1.e-7));
    if(take){
        accepted++;committed+=!hit.empty();
        for(int j:ids)account(j,nets[j].now);
    }else{
        for(int j:ids)erase_net(j);
        for(int j=0;j<int(ids.size());j++)install(ids[j],saved[j]);
        if(!hit.empty())rollbacks++;
    }
    if(take||!hit.empty()){
        action<<calls<<","<<id<<","<<nets[id].paths[k].family<<","<<ids.size()<<","<<take<<","<<before<<","<<(ok?after:-1)<<",0,0,";
        if(hit.empty())action<<"single";
        for(int j:hit)action<<j<<"|";
        action<<"\n";
    }
}
#include "advanced.hpp"
void improve(int skip,int iterations){
    vector<int>order;
    for(int i=1;i<=N;i++)if(!nets[i].locked)order.push_back(i);
    auto initial=calls;budget=initial+iterations;
    int pass=0,lastSnapshot=0;
    // Group repairs count against the same budget. Nonempty DP entries only.
    while(calls<budget){
        // The ticket stream for each sweep is independent of the repair stream.
        mt19937 tickets(uint32_t(seed)+38219u+uint32_t(pass)*0x9e3779b9u);
        shuffle(order.begin(),order.end(),tickets);
        for(int id:order){
            int ticket=tickets()%1000000;double x=double(tickets())/4294967296.;int alt=tickets()%1000000;
            int goal=-1;
            if(permit){
                // Repeated windows with identical IDs/tickets in all four arms.
                const int types[]={0,4,1,2,3,0,4,1,2,3};
                goal=types[pass%10];
            }
            int k=selectKey(id,ticket,pass,goal);
            if(permit)single(id,k);
            else if(stage=="factorial")chain(id,k,x,pass,0.);
            else transaction(id,k,x,alt,pass);
            if(skip>0&&(calls-initial)/skip>lastSnapshot) {
                lastSnapshot=(calls-initial)/skip;
                // Non-destructive checkpoint, never save half a transaction.
                snapshot("checkpoint_"+to_string(calls-initial)+".moves");
            }
            if(calls>=budget)break;
        }
        stats("improve",pass++);
    }
    ensure(calls-initial==iterations,"DP budget exceeded");
}
void report(){
    int n=0;for(int i=1;i<=N;i++)if(!nets[i].bins.empty()){++kept[nets[i].paths[nets[i].now.key].family];++n;}
    ofstream counts(dir+"/counts.csv");
    counts<<"routed,calls,ordinary_dp,spatial_dp,accepted,soft_hits,multi_attempted,multi_committed,rolled_back,ejected,fixed_installs,recovery_entries";
    for(string s:{"evaluated","feasible_or_soft","installed","retained","mode"})for(int f=0;f<5;f++)counts<<","<<s<<f;
    counts<<"\n"<<n<<","<<calls<<","<<ordinaryDP<<","<<forcedDP<<","<<accepted<<","<<softHits<<","<<attempted<<","<<committed<<","<<rollbacks<<","<<ejected<<","<<firstFixed<<","<<recovery;
    for(auto p:{proposed,feasible,admitted,kept,modeCalls})for(int i=0;i<5;i++)counts<<","<<p[i];counts<<endl;
    ensure(attempted==committed+rollbacks,"transaction accounting");
}
int run(int argc,char**argv){
    if(argc!=19)throw runtime_error("catalog labels out mode seed step attempts nDP moveXY joint allow vertical mask labelPenalty crossingFee checkpoint start.moves|- first_stage");
    ios::sync_with_stdio(false);dir=argv[3];stage=argv[4];
    seed=stoi(argv[5]);rng.seed(seed);step=stod(argv[6]);attempts=stoi(argv[7]);
    int iterations=stoi(argv[8]);moveXY=stoi(argv[9]);grouped=stoi(argv[10]);permit=stoi(argv[11]);canLift=stoi(argv[12]);int mask=stoi(argv[13]);
    labelFee=stod(argv[14]);crossFee=stod(argv[15]);int checkpoint=stoi(argv[16]);string start=argv[17];int strategy=stoi(argv[18]);
    ensure(.1<=step&&step<=.30&&attempts>0&&iterations>=0&&labelFee>=0&&crossFee>=0,"parameters");
    ensure(!(permit&&grouped),"allowed-crossing stage only supports single-route optimization");
    ledger.open(dir+"/evaluations.csv");action.open(dir+"/transactions.csv");trace.open(dir+"/progress.csv");
    ledger<<"call,leader,route_id,key,family,mode,assigned,bias,soft_price,feasible_or_soft,lifts,blockers,crossings\n";
    action<<"call,route_id,family,n_routes,committed,before_t,after_t,before_crossings,after_crossings,blockers\n";
    trace<<"stage,pass,calls,routed,crossings,transitions,vertical_mm,length_mm,assigned_flat_mm,ejected,accepted,multi_committed,rollbacks\n";
    init();read_bank(argv[1],argv[2],mask);bool ok=true;
    if(start=="-")ok=construct(strategy==1||strategy==2||strategy==3||strategy==5,strategy==2,strategy>=3?(strategy>=5?2:1):0);
    else restore(start);
    stats("initial",0);snapshot("initial.moves");
    if(stage=="window"){
        // Immutable obstacles. Contact counts belong to the tested route only.
        ofstream out(dir+"/window.csv");out<<setprecision(17);
        out<<"route_id,slot,key,family,feasible,crossings,lifts,length_mm,layer_steps\n";
        for(int i=1;i<=N;i++){
            for(int j=0;j<iterations;j++){
                int f=j<16?0:(j<24?1:(j<32?4:(j<36?2:3)));
                auto& v=nets[i].by[f].empty()?nets[i].by[0]:nets[i].by[f];
                int k=v[(j+uint32_t(i)*589u+uint32_t(seed)*71u)%v.size()];
                Plan p;vector<int>h;
                bool good=probe(i,k,p,h,0,1000.,3,.55,i);
                out<<i<<","<<j<<","<<k<<","<<nets[i].paths[k].family<<","<<good<<","<<p.contacts.size()<<","<<p.n<<","<<p.length<<","<<p.dz<<"\n";
            }
        }
        report();return 0;
    }
    if(permit&&iterations>0){ensure(calls<iterations,"construction exceeded budget");iterations-=int(calls);}
    if(ok&&iterations>0){
        if(permit||stage=="factorial")rng.seed(uint32_t(seed)+64199u);
        if(stage=="pool"||stage=="local"){
            ensure(!permit&&!grouped&&start!="-","stationary experiments");
            if(stage=="pool"){
                ifstream price(dir+"/vertical.in");
                for(int j=1;j<=9;j++){price>>vert[j];ensure(price&&vert[j]>0.,"missing vertical cost");}
            }
            stationary(iterations,stage=="pool");
        }else if(stage=="refine"){
            ensure(!permit&&start!="-","refinement");
            refine(iterations,checkpoint);
        }else improve(checkpoint,iterations);
    }
    snapshot("final.moves");stats("final",0);report();
    return ok?0:2;
}
}
int main(int argc,char**argv){
    try{return unified::run(argc,argv);}
    catch(const exception&e){cerr<<"routing failure: "<<e.what()<<endl;return 1;}
}
