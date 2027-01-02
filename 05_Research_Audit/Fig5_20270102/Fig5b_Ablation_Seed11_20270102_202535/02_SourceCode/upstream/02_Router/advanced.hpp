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
        ensure(!used[j],"cyclic removal");used[j]=true;ids.push_back(j);
        auto &p=nets[j].now;saved.push_back(p);before+=p.n;oldcost+=base(p);erase_net(j);
    };
    auto bind=[&](int j,const Plan&p){install(j,p);after+=p.n;newcost+=base(p);};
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
void refine(int iterations,int skip){
    auto first=calls;budget=first+iterations;
    int pass=0,last=0;
    while(calls<budget){
        vector<int>order;
        for(int i=1;i<=N;i++)if(!nets[i].locked&&nets[i].now.n>0&&
            (nets[i].now.n>2||pass%10==0||rnd()<.088))order.push_back(i);
        shuffle(order.begin(),order.end(),rng);
        for(int i:order){
            auto&r=nets[i];double coin=rnd();
            int key=r.now.key;
            if(moveXY){
                if(r.by[0].size()>40&&coin<.39){
                    auto &v=r.by[0];key=v[v.size()-1-rng()%min(size_t(48),v.size())];
                }else if(pass<=16&&pass<int(r.by[0].size()))key=r.by[0][pass];
                else if(coin<.72)key=selectKey(i,rng()%1000000,pass,-1);
                else if(coin<.90)key=window_key(i,0,pass);
            }
            double cooling=.022*max(0.,1.-(calls-first)/(.84*iterations));
            chain(i,key,rnd(),pass,cooling);
            if(skip>0&&(calls-first)/skip>last){
                last=(calls-first)/skip;snapshot("checkpoint_"+to_string(calls-first)+".moves");
            }
            if(calls>=budget)break;
        }
        stats("refine",pass++);
        ensure(pass<iterations+10000,"no remaining projections");
    }
    ensure(calls==budget,"chain budget");
}

// Leave all other 1,023 guides in place. Every alternative in a local window
// sees exactly the same original board, including the same obstacles.
void stationary(int iterations,bool optical){
    ofstream f(dir+"/trials.moves");f<<setprecision(16);
    vector<int>ids;
    for(int i=1;i<=N;++i)if(!nets[i].locked)ids.push_back(i);
    ensure(iterations%ids.size()==0,"stationary windows require full sweeps");
    int per=iterations/ids.size();
    shuffle(ids.begin(),ids.end(),rng);
    const int fam[]={0,1,2,3,0,1,2,3};
    for(int id:ids){
        auto&r=nets[id];auto&old=r.now;
        vector<int>keys;
        if(optical){
            keys.push_back(old.key);
            // Paired geometric and optical prices on a deterministic spread of the XY bank.
            for(int a=1;a<(per+1)/2;a++){
                int goal=fam[(a-1)%8];
                if(a<6)goal=0;
                int k=window_key(id,goal,a);
                auto &v=r.by[goal].empty()?r.by[0]:r.by[goal];
                for(int q=0;q<int(v.size())&&find(keys.begin(),keys.end(),k)!=keys.end();q++)
                    k=v[(q+id+seed)%v.size()];
                keys.push_back(k);
            }
        }
        for(int j=0;j<per;j++){
            int k=optical?keys[j/2]:window_key(id,fam[j%8],j/4+301);
            Plan p;vector<int>none;
            string style="local";
            if(optical){
                // Minimize excess length or vertical excess loss on exactly the
                // same projections. Their union is given to all four objectives.
                style=(j%2?"opt":"len");priceV=j%2;feeZ=0.;
                feeL=priceV?.00125:1.;
            }
            if(!probe(id,k,p,none,0.,old.n+.999999,0,0.,id))continue;
            ensure(none.empty()&&p.n<=old.n,"stationary violation");
            f<<calls<<" "<<style<<" "<<id<<" "<<p.key;
            for(auto&m:p.moves)f<<" "<<m.seg<<" "<<m.u<<" "<<m.to;
            f<<"\n";
        }
    }
    ensure(bool(f),"stationary output");
    stats("stationary",per);
}
