// Both molds use the same bar diameter, shoulder spacing and axis. -Z is front.
// The rider shares its eye transform, never the world camera or collision box.
// The police instrument slope sits below the bar. Frame both dials
// at eye level, converging on the same over-the-shoulder look-down.
const float lift=motorcycle?1.f-reach:0.f;
const float dip=.421f+.83f*down+.114f*lift+.048f*stick*stick*(1.f-reach);
const float s=SDL_sinf(dip),c=SDL_cosf(dip);
const float height=1.695f+.145f*reach-.054f*lift, behind=.17f-.675f*reach+.089f*lift;
pose(rig,.044f*reach,-height*c+behind*s,height*s+behind*c,0,-dip,3.14159265f);

// Rotate around the raked tube through the head, not a vertical axis
// through the rider. The grips, bell, lamp, fork and front hub move as one.
constexpr float rake=.3522f;
const float steer=.398f*stick;
D3DRMMATRIX4D unseat,yaw,reseat,steering,joint,front;
pose(unseat,0,0,0,0,-rake,0);
pose(yaw,0,0,0,0,0,steer);
pose(reseat,0,0,0,0,rake,0);
D3DRMMatrixMultiply(joint,unseat,yaw);
D3DRMMatrixMultiply(steering,joint,reseat);
for(int j=0;j<3;++j)
    steering[3][j]=(j==1?.902f:j==2?-.45108f:0.f)-.902f*steering[1][j]+.45108f*steering[2][j];
D3DRMMatrixMultiply(front,steering,rig);
auto& bike=RoomControls::bicycle();
bike.active=true;
const float velocity=SDL_GetFloatProperty(props,motorcycle?"moto.roll":"control.velocity",0.f);
rideRoll=SDL_fmodf(rideRoll-dt*velocity/(motorcycle?.269f:.35f),6.2831853f);
for(const auto& a:tracks){
    if(a.mode==(motorcycle?175u:173u))submit(a,rig);
    if(a.mode==(motorcycle?176u:174u))submit(a,front);
    if(a.mode==(motorcycle?177u:171u)){
        D3DRMMATRIX4D hub,wheel;
        pose(hub,a.poses[9],a.poses[10],a.poses[11],0,rideRoll,0);
        D3DRMMatrixMultiply(wheel,hub,a.poses[11]<0.f?front:rig);
        submit(a,wheel);
    }
    if(motorcycle && (a.mode==178 || a.mode==179 || a.mode==181)){
        // motorPanel.py stores each pivot in the same sloping dashboard.
        // Rotate the needle and fill the tank strip in that local plane.
        D3DRMMATRIX4D pivot={},mount,anim,model;
        pivot[3][3]=1;
        for(int j=0;j<12;++j)pivot[j/3][j%3]=a.poses[j];
        D3DRMMatrixMultiply(mount,pivot,front);
        if(a.mode==178){
            submit(a,mount);
            if(behind>-.22f)bike.info=project(mount,0,0,0,.052f);
            continue;
        }
        if(a.mode==179){
            const float speed=SDL_GetFloatProperty(props,"moto.speed",0.f);
            pose(anim,0,0,0,2.44f*speed-1.22f,0,0);
        }else{
            const float fuel=SDL_GetFloatProperty(props,"moto.fuel",1.f);
            if(fuel<.001f)continue;
            pose(anim,0,0,0,0,0,0);
            anim[1][1]=fuel;
        }
        D3DRMMatrixMultiply(model,anim,mount);
        submit(a,model);
    }
}
if(!motorcycle){
    bike.bell=project(front,0,1.25f,-.333f,.078f);
    bike.lever=project(front,-.143f,1.28f,-.333f,.066f);
    // At a steep pitch the bell and crossbar cover the info tile.
    if(behind>-.155f)bike.info=project(front,0,1.004f,-.303f,.060f);
}

// Seat at the U in the frame. The two feet straddle the fixed crank.
// Turn the shoulders a little into the bend to take up some reach.
D3DRMMATRIX4D seat,hips,torso,lean;
pose(seat,0,.264f,.188f-.046f*reach+.071f*lift,0,0,0);
D3DRMMatrixMultiply(hips,seat,rig);
// Lean the shoulders back a little over the saddle in the higher
// motorcycle cockpit. The torso clears the dials through either turn.
swing(lean,0,-.043f+.147f*reach+.193f*lift);
D3DRMMATRIX4D followBar,bent;
pose(followBar,0,0,0,0,0,.48f*steer);
D3DRMMatrixMultiply(bent,lean,followBar);
D3DRMMatrixMultiply(torso,bent,hips);
body(0,torso);
body(2,torso);
for(int side=0;side<2;++side){
    const float sign=side?1.f:-1.f;
    D3DRMMATRIX4D pedal,leg;
    swing(pedal,8+side,.253f);
    D3DRMMatrixMultiply(leg,pedal,hips);
    body(8+side,leg);
    D3DRMMATRIX4D handle,palm;
    pose(handle,sign*.42f,1.136f,-.295f,0,0,-sign*.1831f);
    D3DRMMatrixMultiply(palm,handle,front);
    bike.hands[side]=project(palm,0,0,0,.129f);
    hold(side,torso,palm);
}
