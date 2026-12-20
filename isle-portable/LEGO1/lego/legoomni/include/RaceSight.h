#pragma once
// Only the six looping, silent CARRACER presentations. The track notifications,
// collision boundaries, scoring, skeleton kick phases and stop cues stay native.
#include <SDL3/SDL_stdinc.h>
namespace RaceSight {
// Both walkers cross more than one legacy visibility zone. The pizza
// presenter still owns their poses at its original authored cue.
inline bool walker(const char* name) {
    return name && (*name=='s'||*name=='S') &&
        (!SDL_strcasecmp(name,"skelton1") || !SDL_strcasecmp(name,"skeleton"));
}
struct Cue {
    int lead, action, layer;
    float x,z,nx,nz;
    bool loaded=false;
    int epoch=-1;
};
inline Cue* cues(){
    static Cue list[]={
        {19,21,57,-59.1885f,0,-1,0},
        {20,22,22,-171,0,-1,0},
        {20,23, 0,-171,0,-1,0},
        { 9,42,59,0,272.374f,0,-1},
        { 9,45,52,-614.0632f,160.0632f,.71677858f,-.69730091f},
        { 9,46,53,-614.0632f,160.0632f,.71677858f,-.69730091f},
    };
    return list;
}
inline void reset(){
    for(int i=0;i<6;++i){cues()[i].loaded=false;cues()[i].epoch=-1;}
}
// In the approach sample the loop *back* from the script plane, so slowing
// down or pausing never advances the hazard past its original starting pose.
inline int sample(const Cue& c, int now,int duration,float x,float z){
    if(c.epoch>=0) return (now<c.epoch?0:now-c.epoch)%duration;
    float d=(x-c.x)*c.nx+(z-c.z)*c.nz;
    int seek=d<0?int(-d*(1000.f/30.f)):0;
    return (duration-seek%duration)%duration;
}
}
