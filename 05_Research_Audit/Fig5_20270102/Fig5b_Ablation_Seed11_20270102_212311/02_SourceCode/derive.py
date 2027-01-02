"""Derive the experimental build directly from the pinned First-Zero implementation.
Every changed block is accounted for in weave.diff. No prior layouts or moves are accepted."""
import hashlib,difflib
from pathlib import Path
root=Path(__file__).resolve().parent
src=root/'original_A/weave.cpp'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='dc1b31c3b0fd958c088984d81b2047deab3ee3166f4b479a7b5acbbce84f3879'
old=s=src.read_text(encoding='utf8')
def swap(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a)
    s=s.replace(a,b)
def span(a,b,t):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+t+s[j:]
swap('#include <algorithm>',r'''#define NOMINMAX
#include <windows.h>
#include <tuple>
#include <algorithm>''')
swap('    vector<int> adj;',r'''    vector<int> adj;
    int device=0; // 0 planar, positive = head of rigid elevation-turn, -1 interior
''')
swap('    vector<Jump> jumps;',r'''    vector<Jump> jumps;
    int key=0, family=0; double arc_length=0;
    bool tilted=false;''')
swap('struct Ramp {',r'''vector<Path> alternatives[N+1];
struct Device { int dz=0; vector<array<unsigned,Z>> masks; };
vector<Device> devices(1);
long long nDP=0, nEval=0, rerouted=0;
int iteration=0,phase=0;
ofstream trace,probes,selected,removals;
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
struct Ramp {''')
span('    for(int j=1;j<=N;j++){\n        Path &q=p[j]; int n;', '        q.first=cells.size();',r'''    cells.reserve(2100000);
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
''')
swap('            in>>arc>>len>>a.x>>a.y>>b.x>>b.y>>c.x>>c.y>>r>>alpha>>t;',r'''            in>>arc>>len;
            if(!in||len<=0)throw runtime_error("bad element");
            q.arc_length+=len;
            if(arc==2){device_block(q,seg,in);continue;}
            in>>a.x>>a.y>>b.x>>b.y>>c.x>>c.y>>r>>alpha>>t;
            if(!in||(arc!=0&&arc!=1))throw runtime_error("bad projection");''')
swap('at(min(len,(k+1)*step)),j,seg,run,k*step','at(min(len,(k+1)*step)),id,seg,run,k*step')
swap('        auto &r=ramp[z][m.to];',r'''        if(last<q.n && q.cell(last).device>0){
            const auto &d=devices[q.cell(last).device];
            if(m.from!=z||z+d.dz!=m.to||m.i!=last)throw runtime_error("missed skew");
            for(const auto& row:d.masks)q.cell(last++).mask=row[z];
            z=m.to;continue;
        }
        auto &r=ramp[z][m.to];''')
swap('    ofstream out(file); out<<setprecision(15);',r'''    ofstream out(file),keys(file+".keys"); out<<setprecision(15); 
    if(!out||!keys)throw runtime_error("snapshot open");''')
swap('        out<<j;',r'''        keys<<j<<" "<<q.key<<" "<<q.family<<"\n";out<<j;''')
swap('c.u+ramp[m.from][m.to].pad','(c.device>0?0.:c.u+ramp[m.from][m.to].pad)')
span('// Projected-length propagation','struct Prev',r'''// All search phases are loss-free. Phase 1 reduces jumps. Phase 2 adds exact arc excess length.
bool polishing=false;
double jump_cost(int dz){return 1.+(phase==2?.001*add_length(dz):0.);}
''')
swap('float(db[abs(b-a)]+jump_fee)','float(jump_cost(b-a))')
swap('        int low=max(a-D,0), high=min(a+D,Z-1);','        ++nDP;\n        int low=max(a-D,0), high=min(a+D,Z-1);')
swap('            if(q.cell(i).run>=ramp[0][1].n){',r'''            // A rigid device is an additional mandatory star edge. Its full occupied bands are priced.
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
            if(q.cell(i).run>=ramp[0][1].n){''')
swap('    void route(Path &q,float cong,int mode){',r'''    bool route(Path &q,float cong,int mode){
        ++nEval;long long startCalls=nDP;''')
swap('        best=prefix[n][q.src];js.clear();','        best=q.tilted?INF:prefix[n][q.src];js.clear();')
swap('        assign(q,js);\n    }\n} solver;',r'''        bool success=best<INF*.5f;
        probes<<nEval<<","<<phase<<","<<iteration<<","<<q.id<<","<<q.key<<","<<q.family<<","<<mode<<","<<q.init<<","<<(nDP-startCalls)<<","<<success<<","<<(success?int(js.size()):-1)<<","<<best<<"\n";
        if(!success)return false;
        assign(q,js);return true;
    }
} solver;''')
span('// Checkpoints contain only','int conflicts(Path &q)',r'''// Only a newly calculated plan may be installed. There is no archived-checkpoint reader.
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
''')
span('double extra(const vector<Jump>&js){','int main(int argc,char**argv){',r'''void report(string tag,int it,int count,int pairs,int bad,int revisited){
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
''')
span('    if(argc<4)', '    int rounds=',r'''    if(argc!=12||!getenv("START_QPC")||!getenv("TIME_LIMIT"))return 1;
    timerStart=stod(getenv("START_QPC"));limitSeconds=stod(getenv("TIME_LIMIT"));
    ios::sync_with_stdio(false);
    trace.open("progress.csv");probes.open("evaluations.csv");selected.open("selected.csv");
    trace<<"stage,iteration,elapsed_s,dp_calls,candidate_evaluations,uncontested,pending,conflict_pairs,conflict_cells,revisited,reroutes_total,transitions_all,length_all_m\n";
    probes<<"call,phase,iteration,route_id,key,family,mode,init,star_dp,valid_schedule,transitions,score\n";
    selected<<"route_id,key,family,initial_label,initial_main,initial_transitions,projected_path_mm\n";
''')
span('    if(argc>=10&&string(argv[7])=="polish"){','    shuffle(order.begin(),order.end(),gen);',r'''    // Read the requested label only on the first sweep. OFF uses all admissible stars.
    if(init!=0&&init!=1)throw runtime_error("initialization");
    for(int j:order)if(init&&p[j].init!=p[j].src)throw runtime_error("converted label in OFF arm");
    trace<<"ready,-1,"<<setprecision(15)<<secs()<<",0,0,0,1024,0,0,0,0,0,0"<<endl;
''')
swap('        bias=style/(1+it*.3f);',r'''        iteration=it;
        int revisited=it?int(order.size()):0;
        rerouted+=revisited;
        bias=style/(1+it*.3f);''')
swap('            solver.route(p[j],(1.f+min(it*.015f,3.f))*(.45f+1.1f*rand01()),it?1:init);',r'''            float congestion=(1.f+min(it*.015f,3.f))*(.45f+1.1f*rand01());
            if(!it)first_choice(j,congestion,init);
            else if(!solver.route(p[j],congestion,1))throw runtime_error("star replan");
            if(expired()&&it)break;''')
swap('        order.clear();',r'''        if(!it)prune();
        order.clear();''')
swap('        if(cnt==0)return 0;',r'''        int bad=0;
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
        }''')
swap('ofstream trace,probes,selected,removals;', 'ofstream trace,probes,selected;')
assert 'void restore' not in s and 'db['not in s and 'G4'not in s
for name,t in [('weave.cpp',s),('weave.diff',''.join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),fromfile='A/weave.cpp',tofile='B/weave.cpp')))]:
    dest=root/name
    if dest.exists():assert dest.read_text(encoding='utf8')==t
    else:dest.write_text(t,encoding='utf8')
print('A source',len(old.splitlines()),'lines, B',len(s.splitlines()))

