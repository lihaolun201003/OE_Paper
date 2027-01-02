// Bounded recursive displacement and stationary local proposal experiments.
// Included in namespace unified. No board is committed until every removed net is reinstalled.
void chain(int id,int k,double x,int pass,double cooling){
    const int width=6;
    Plan lead;vector<int>hit;
    const auto old=nets[id].now;
    double price=grouped&&x<.72?.018+.21*x:0.;
    if(!probe(id,k,lead,hit,price,old.n+.92,0,0.,id))return;
    if(!hit.empty())softHits++;
    if(hit.size()>width||calls+int(hit.size())>budget||
        any_of(hit.begin(),hit.end(),[](int j){return nets[j].locked;}))return;
    vector<int>ids;
    vector<Plan>saved;
    array<bool,N+1>used{};
    int before=0,after=0;double oldcost=0,newcost=0;
    auto remove=[&](int j){
        if(j!=id)++displaced;
        ensure(!used[j],"cyclic removal");used[j]=true;ids.push_back(j);
        auto &p=nets[j].now;saved.push_back(p);before+=p.n;oldcost+=p.length;erase_net(j);
    };
    auto bind=[&](int j,const Plan&p){install(j,p);after+=p.n;newcost+=p.length;};
    remove(id);
    shuffle(hit.begin(),hit.end(),rng);
    for(int j:hit)remove(j);
    bind(id,lead);
    bool ok=true;
    int remaining=before-old.n;
    for(int off=1;off<int(ids.size());++off){
        int j=ids[off];bool found=false;auto curr=saved[off];
        remaining-=curr.n;
        int room=before-remaining-after;
        if(room<0){ok=false;break;}
        for(int t=0;t<6&&calls<budget;t++){
            bool soft=t>=4;
            if(soft&&int(ids.size())>=width+1)break;
            int key=t==0||t==4||!moveXY?curr.key:selectKey(j,rng()%1000000,pass+t,-1);
            if(t>0&&t<4&&key==curr.key)continue;
            if(t==5&&key==curr.key)continue;
            double cap=room+.94;
            if(t==0&&room>curr.n&&moveXY&&rnd()<.6)cap=curr.n+.65;
            vector<int>ad;Plan fix;
            if(!probe(j,key,fix,ad,soft?.026+.14*rnd():0.,cap,0,0.,id))continue;
            if(int(ad.size()+ids.size())>width+1||calls+int(ad.size())+int(ids.size())-off-1>budget)continue;
            if(any_of(ad.begin(),ad.end(),[&](int v){return used[v]||nets[v].locked;}))continue;
            bind(j,fix);found=true;
            for(int v:ad){remaining+=nets[v].now.n;remove(v);}
            break;
        }
        if(!found){ok=false;break;}
    }
    bool multi=ids.size()>1;
    if(multi)attempted++;
    // A cooling allowance on geometric cost only. Count is never allowed to grow.
    bool take=ok&&(after<before||(after==before&&
                  (newcost<oldcost-1.e-7||(cooling>0&&newcost-oldcost<cooling*min(-log(max(rnd(),1.e-10)),3.)))));
    if(take){
        accepted++;committed+=multi;
        for(int j:ids)account(j,nets[j].now);
    }else{
        for(int j:ids)erase_net(j);
        for(int j=0;j<int(ids.size());++j)install(ids[j],saved[j]);
        if(multi)rollbacks++;
    }
    if(take||multi){
        action<<calls<<","<<id<<","<<nets[id].paths[k].family<<","<<ids.size()<<","<<take<<","<<before<<","<<(ok?after:-1)<<",0,0,";
        if(!multi)action<<"single";
        for(int t=1;t<int(ids.size());t++)action<<ids[t]<<"|";
        action<<"\n";
    }
}
