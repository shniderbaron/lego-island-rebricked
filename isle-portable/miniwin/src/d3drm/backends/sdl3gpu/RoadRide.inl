// Separate from the racing HUD. Work in the vehicle's own stud scale, -Z forward.
// The foreground lens pitches around the driver, never the navigation camera.
auto& road=RoomControls::road();
road.active=true;
const bool dune=deck==RoomControls::Road::buggy;
const bool medic=deck==RoomControls::Road::ambulance;
const float top=dune?1.05f:medic?1.198f:1.104f;
const float height=top+(dune?.592f:.577f)+.17f*reach;
const float behind=(dune?.274f:medic?.244f:.343f)-.585f*reach;
const float dip=(dune?.423f:medic?.252f:.291f)+(.846f-(dune?.069f:0.f))*down+.021f*stick*stick*(1.f-reach);
const float sn=SDL_sinf(dip),cs=SDL_cosf(dip);
pose(rig,0,-height*cs+behind*sn,height*sn+behind*cs,0,-dip,3.14159265f);
const float motion=SDL_GetFloatProperty(props,"road.roll",0.f);
const float tank=SDL_GetFloatProperty(props,"road.fuel",1.f);
const float speedFraction=SDL_GetFloatProperty(props,"road.speed",0.f);
const bool honk=SDL_GetBooleanProperty(props,"road.honk",false);
const ActorTrack* pieces[11]={};
const ActorTrack *needle=nullptr,*level=nullptr;
for(const auto& a:tracks){
    if(a.mode>=200 && a.mode<=210)pieces[a.mode-200]=&a;
    if(a.mode==179)needle=&a;
    if(a.mode==181)level=&a;
}
auto attach=[&](D3DRMMATRIX4D out,const D3DRMMATRIX4D parent,float x,float y,float z,
                float spin=0.f,float pitch=0.f,float yaw=0.f,float scale=1.f){
    D3DRMMATRIX4D local;
    pose(local,x,y,z,spin,pitch,yaw);
    for(int i=0;i<3;i++)for(int j=0;j<3;j++)local[i][j]*=scale;
    D3DRMMatrixMultiply(out,local,parent);
};
D3DRMMATRIX4D control,button;
if(dune){
    submit(*pieces[0],rig);
    // A double knuckle on the original gray front axle. The outer tire
    // follows a wider arc. Spin in hub space before applying the turn.
    const float yaw=.37f*stick;
    attach(control,rig,0,1.f,-.313f,0,0,yaw);
    submit(*pieces[1],control);
    tireAngle=SDL_fmodf(tireAngle-dt*motion/.40625f,6.2831853f);
    for(float side:{-1.f,1.f}){
        D3DRMMATRIX4D hub,tire;
        const float turn=SDL_atan2f(1.567f*SDL_sinf(yaw),1.567f*SDL_cosf(yaw)+side*.594f*SDL_sinf(yaw));
        attach(hub,rig,side*.594f,.40625f,-.739f,0,0,turn);
        attach(tire,hub,0,0,0,0,tireAngle,side<0?3.14159265f:0);
        submit(*pieces[2],tire);
    }
    attach(button,control,0,.124f,.118f-(honk?.012f:0),0,0,0,.787f);
}else{
    submit(*pieces[medic?3:4],rig);
    // Tilt the steering column once. Spokes and both palms roll on the
    // same shaft, the horn graphic remains upright on the center cap.
    D3DRMMATRIX4D shaft;
    attach(shaft,rig,0,top-.049f,medic?-.397f:-.316f,0,-.603f);
    attach(control,shaft,0,0,0,.74f*stick);
    D3DRMMATRIX4D rim;
    attach(rim,control,0,0,0,0,0,0,.867f);
    submit(*pieces[5],rim);
    attach(button,shaft,0,0,.027f-(honk?.012f:0));
}
submit(*pieces[6],button);
road.horn=project(button,0,0,.011f,dune?.069f:.077f);

// Attach the instruments at the surface of the actual cowl. On the tow
// truck the outer pair sits closer to the driver on the two shoulders.
for(int slot=0;slot<4;++slot){
    // Left to right. 7 = info, 8 = fuel, 9 = speed, 10 = radio grille.
    constexpr int faces[][4]={{7,8,9,10},{8,9,7,10},{8,9,10,7}};
    const int mode=faces[dune?0:medic?1:2][slot];
    const bool outer=slot==0 || slot==3;
    const float x=dune?(.231f-.154f*slot):(slot<2?1.f:-1.f)*(medic?(outer?.484f:.323f):(outer?.494f:.321f));
    const float scale=dune?1.434f:1.61f;
    const float face=dune?-.223f:medic?-.470f:outer?-.245f:-.345f;
    const float y=dune?.946f:top-.103f;
    D3DRMMATRIX4D mount;
    const float depth=scale*(mode==10?.019f:mode==7?.021f:.031f);
    attach(mount,rig,x,y+(dune?0.f:depth*.462f),face+depth*(dune?1.f:.887f),0,dune?0.f:-.48f,0,scale);
    if(mode==10)for(int i=0;i<3;++i)for(int j=0;j<3;++j)mount[i][j]*=.659f;
    submit(*pieces[mode],mount);
    if(mode==7)road.info=project(mount,0,0,.003f,.052f);
    if(mode==9){
        D3DRMMATRIX4D hand;
        attach(hand,mount,0,0,-.010f,2.44f*speedFraction-1.22f);
        submit(*needle,hand);
    }
    if(mode==8 && tank>.001f){
        D3DRMMATRIX4D strip;
        attach(strip,mount,-.020f,-.023f,-.013f);
        for(int j=0;j<3;++j)strip[1][j]*=tank;
        submit(*level,strip);
    }
}

D3DRMMATRIX4D hips,torso,lean;
pose(lean,0,.311f,.419f-.297f*reach,0,0,0);
D3DRMMatrixMultiply(hips,lean,rig);
swing(lean,0,-.266f+.343f*reach);
D3DRMMatrixMultiply(torso,lean,hips);
body(0,torso);
body(2,torso);
for(int side=0;side<2;side++){
    const float sign=side?1.f:-1.f;
    D3DRMMATRIX4D leg,seat,palm;
    swing(seat,8+side,1.526f);
    D3DRMMatrixMultiply(leg,seat,hips);
    body(8+side,leg);
    if(dune)attach(palm,control,.397f*sign,.223f,.106f,0,0,-.287f*sign);
    else attach(palm,control,.176f*sign,-.061f,0,1.237f*sign);
    road.hands[side]=project(palm,0,0,0,dune?.121f:.085f);
    hold(side,torso,palm,dune?1.f:.655f);
}
