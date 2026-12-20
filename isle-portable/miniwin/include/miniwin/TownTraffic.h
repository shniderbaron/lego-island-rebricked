#pragma once
#include <cmath>
#include <algorithm>

// Shared route clock. All five cars keep the same arc-length separation,
// even through a pedestrian stop, a U-turn or a long frame.
namespace Town {
constexpr int Count=5;
struct Car {
    float x=0,y=0,z=0,dx=0,dz=1,turn=0,steer=0;
};
struct Walker {float x,z;};
struct Fleet {
    const float* row=nullptr;
    unsigned n=0;
    float length=0,progress=0,speed=0,roll=0,time=0,hold=0,cooldown=0,nod=0,rate=0;
    bool brake=false,active=false;
    struct Stop {float pos;int group;};
    Stop lights[8]{};
    int count=0,bends=0;
    float turns[2]{},skip=0;
    int stopped=-1;
    Car cars[Count]{};
    // Native cast IDs are stable across animation changes. Save only
    // positions, never actor pointers, and expire the list every video tick.
    static constexpr unsigned ActorSlots=80;
    struct Sight { unsigned tick=0; float t=0,x=0,z=0,vx=0,vz=0; };
    Sight seen[ActorSlots]{};
    Walker live[ActorSlots*3]{};
    unsigned actorTick=1,liveCount=0;
    void beginActors(){ ++actorTick;liveCount=0; }
    void observeActor(unsigned id,float x,float y,float z){
        if(id>=ActorSlots || !(x>-40 && x<33 && z>-63 && z<0 && y>-.45f && y<1.52f))return;
        Sight& p=seen[id];
        if(p.tick==actorTick)return;
        float dt=time-p.t,vx=0,vz=0;
        if(p.tick+1==actorTick && dt>.001f && dt<.16f){
            float dx=(x-p.x)/dt,dz=(z-p.z)/dt;
            // Blend out the walking bob, ignore teleports and respawns.
            if(dx*dx+dz*dz<81.f){
                float u=std::min(1.f,dt*12.f);
                vx=p.vx+u*(dx-p.vx);vz=p.vz+u*(dz-p.vz);
            }
        }
        p={actorTick,time,x,z,vx,vz};
        live[liveCount++]={x,z};
        if(vx*vx+vz*vz>.16f){
            live[liveCount++]={x+.4f*vx,z+.4f*vz};
            live[liveCount++]={x+.8f*vx,z+.8f*vz};
        }
    }
    // Each sample uses the same width as a cast pose. Direction is
    // interpolated as a unit vector, so it wraps through north cleanly.
    void bind(const float* poses,unsigned size,float lap){
        if(!poses||size<16||!std::isfinite(lap)||lap<40||lap>1000)return;
        row=poses;n=size;length=lap;
        for(unsigned i=0;i<n;i++){
            if(row[12*i+8]==1 && bends<2)turns[bends++]=length*i/n;
            float f=row[12*i+6];
            if((f==1||f==2)&&count<8)lights[count++]={length*i/n,int(f)-1};
        }
        locate();
    }
    float wrap(float s)const{return s-length*std::floor(s/length);}
    Car sample(float s)const{
        float q=wrap(s)*n/length;
        unsigned i=unsigned(q)%n;
        const float *a=row+12*i,*b=row+12*((i+1)%n);
        float u=q-std::floor(q);
        auto mix=[&](int j){return a[j]+u*(b[j]-a[j]);};
        float x=mix(3),z=mix(4),l=std::sqrt(x*x+z*z);
        if(l<.01f)return {};
        return {mix(0),mix(1),mix(2),x/l,z/l,a[5],mix(7)};
    }
    void locate(){for(int k=0;k<Count;k++)cars[k]=sample(progress+length*k/Count);}
    // 0 red, 1 amber, 2 green. All-red clearance in both directions.
    int aspect(int group,bool side=false)const{
        float u=std::fmod(time+group*6.7f,20.f);
        return side?(u<14.3f?0:u<18.f?2:u<19.2f?1:0):(u<12.1f?2:u<13.55f?1:0);
    }
    bool flash(int i)const{return std::fmod(time+.17f*i,.78f)<.395f;}
    // Distance to front of the car at which the pedestrian safety envelope
    // first touches the swept path. A person behind can walk away freely.
    float ahead(float pos,const Car& c,Walker p,float width)const{
        float x=p.x-c.x,z=p.z-c.z;
        float forward=c.dx*x+c.dz*z,side=c.dz*x-c.dx*z;
        if(forward<-.08f||x*x+z*z>52.f)return 30;
        if(std::fabs(side)<width&&forward<2.0f)return 0;
        for(int i=0;i<20;++i){
            float d=.25f*i;
            auto a=sample(pos+d);
            x=p.x-a.x;z=p.z-a.z;
            if(std::fabs(x*a.dz-z*a.dx)<width && std::fabs(x*a.dx+z*a.dz-1.12f)<1.16f)
                return d;
        }
        return 30;
    }
    bool step(float dt,Walker player,float radius,const Walker* people,int size){
        if(!row||dt<=0)return false;
        time+=dt;cooldown-=dt;hold-=dt;
        int next=-1;
        float bend=30;
        float limit=3.36f,hard=20.f,stop=30,nearPlayer=30;
        for(int k=0;k<Count;k++){
            auto& c=cars[k];
            float s=progress+length*k/Count;
            const Car look=sample(s+1.17f);
            float curvature=std::max(std::fabs(c.steer),std::fabs(look.steer));
            limit=std::min(limit,3.36f-1.79f*std::min(1.f,curvature*1.42f));
            for(int j=0;j<bends;j++){
                if(stopped==k*2+j && skip>0.f)continue;
                float d=wrap(turns[j]-s);
                if(d<bend){bend=d;next=k*2+j;}
            }
            for(int j=0;j<count;j++){
                float d=wrap(lights[j].pos-s);
                if(d>6.f)continue;
                int light=aspect(lights[j].group);
                if(light==2)continue;
                // Don't stand on the brakes for an amber once committed.
                if(light==1 && d<speed*speed*.135f && speed>.18f)continue;
                stop=std::min(stop,d);
            }
            if(radius>0)nearPlayer=std::min(nearPlayer,ahead(s,c,player,radius));
            for(int j=0;j<size;j++)hard=std::min(hard,ahead(s,c,people[j],1.035f));
            for(unsigned j=0;j<liveCount;j++)hard=std::min(hard,ahead(s,c,live[j],1.32f));
        }
        if(bend<.024f && speed<.28f && next>=0){
            hold=.59f;skip=1.52f;stopped=next;
        }
        stop=std::min(stop,bend);
        bool sound=false;
        if(nearPlayer<3.4f && speed>1.65f && cooldown<=0 && !brake){
            cooldown=3.5f;sound=true;
        }
        hard=std::min(hard,nearPlayer);
        if(hard<.7f)hold=.34f;
        float room=std::max(0.f,std::min(stop,hard-.48f));
        float target=std::min(limit,std::sqrt(room*(stop<hard?5.5f:7.8f)));
        if(hold>0 || room<.018f)target=0;
        float previous=speed;
        speed+=std::max(-dt*(nearPlayer<2.5f?9.f:4.3f),std::min(dt*1.68f,target-speed));
        float ds=std::min(room,speed*dt);
        if(ds<speed*dt)speed=ds/dt;
        brake=(target<limit-.02f&&speed>target-.025f)||speed<.06f;
        skip-=ds;
        progress=wrap(progress+ds);
        roll=std::fmod(roll+ds/.25f,6.28318531f);
        // Damped suspension about the axle plane, without moving tire contact.
        rate+=(previous-speed)*.228f-(nod*176.f+rate*13.2f)*dt;
        nod=std::max(-.024f,std::min(.027f,nod+rate*dt));
        locate();return sound;
    }
    bool advance(float dt,Walker player,float width,const Walker* people=nullptr,int size=0){
        bool chirp=false;
        while(dt>0.f){
            float h=std::min(dt,.016667f);
            chirp|=step(h,player,width,people,size);dt-=h;
        }
        return chirp;
    }
    // Walk or slide around the rounded footprint. Substeps also handle
    // a fast skateboard. Never pull a player onto the street after a teleport.
    void slide(float x,float y,float z,float& tx,float& tz,float radius)const{
        if(!active||!row)return;
        float ax=tx-x,az=tz-z;
        float dist=std::sqrt(ax*ax+az*az);
        if(dist>6.f||dist<1.e-6f)return;
        int steps=1+int(dist/.1f);ax/=steps;az/=steps;
        for(int i=0;i<steps;i++){
            float ux=ax,uz=az;
            for(const auto& c:cars){
                float rx=x-c.x,rz=z-c.z;
                if(std::fabs(y-c.y)>2.1f || rx*rx+rz*rz>12.f)continue;
                float f=rx*c.dx+rz*c.dz,s=rx*c.dz-rz*c.dx;
                float a=f-std::max(-1.05f,std::min(1.05f,f)),b=s-std::max(-.49f,std::min(.49f,s));
                float r=std::sqrt(a*a+b*b);
                if(r<.0001f)continue;
                float nx=(a*c.dx+b*c.dz)/r,nz=(a*c.dz-b*c.dx)/r;
                float gap=std::max(0.f,r-(.21f+radius));
                float correction=std::min(0.f,ux*nx+uz*nz+gap);
                ux-=nx*correction;uz-=nz*correction;
            }
            x+=ux;z+=uz;
        }
        tx=x;tz=z;
    }
};
// A quick rubber chirp with a falling resonance and a short grainy tail.
inline void squeak(float* out,int count){
    unsigned rng=2379;
    float phase=0,grain=0;
    for(int i=0;i<count;i++){
        float u=float(i)/count;
        rng=1664525u*rng+1013904223u;
        grain=.86f*grain+.14f*(int(rng>>16)-32768)/32768.f;
        float hz=1320.f+235.f*std::sin(4.1f*u)-510.f*u+grain*240;
        phase+=6.2831853f*hz/24000.f;
        float env=std::min(1.f,52*u)*(1-u)*(1-u)*(.85f+.15f*std::sin(u*90));
        out[i]=.120f*env*(std::sin(phase)+.32f*std::sin(2.012f*phase)+1.39f*grain);
    }
}
}

