// Stepping happens once per rendered game frame. The shadow and color
// passes read identical transforms, including glass, drivers and lights.
void Direct3DRMSDL3GPURenderer::TickTraffic(float dt,const D3DRMMATRIX4D& cam)
{
    auto props=SDL_GetGlobalProperties();
    if(!town.row){
        for(const auto& a:tracks)if(a.mode==299)town.bind(a.poses.data(),a.frames,a.end);
        if(!town.row)return;
        SDL_SetPointerProperty(props,"town.traffic",&town);
        SDL_Log("Town loop: %u samples, %.2f long, %d drivers, %d stops",town.n,town.length,Town::Count,town.count);
    }
    town.active=true;
    const auto pilot=SDL_GetNumberProperty(props,"view.cockpit",0);
    float width=pilot==2?1.72f:1.19f;
    if(cam[3][1]>2.9f||cam[3][1]<-.5f||pilot==1||pilot==3)width=0;
    // Use the same progress and stops as the four walking rigs. Waiting
    // pedestrians stay on the pavement, walkers already crossing have priority.
    Town::Walker people[4];
    int n=0;
    const float lanes[][4]={{21.2f,-29,10,0},{-7,-43.3f,0,-8.05f},{1,-24,9,0},{25.1f,22.63f,7,0}};
    for(int k=0;k<4;k++){
        float a=crossingTime[k]/(10.5f+k*.43f);
        float f=a-SDL_floorf(a);
        if(f<=.21f||f>=.89f)continue;
        float u=(f-.21f)/.68f;
        if(a>=1.f)u=1.f-u;
        people[n++]={lanes[k][0]+u*lanes[k][2],lanes[k][1]+u*lanes[k][3]};
    }
    if(town.advance(dt,{cam[3][0],cam[3][2]},width,people,n)){
        if(!brakeStream){
            SDL_AudioSpec format{SDL_AUDIO_F32,1,24000};
            brakeStream=SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK,&format,nullptr,nullptr);
            if(brakeStream)SDL_ResumeAudioStreamDevice(brakeStream);
        }
        if(brakeStream){
            float sound[5280];
            Town::squeak(sound,SDL_arraysize(sound));
            SDL_PutAudioStreamData(brakeStream,sound,sizeof(sound));
        }
    }
    static_assert(Town::Count < SDL_arraysize(m_fragmentShadingData.vehicleBeams));
    for(int index=0;index<Town::Count;++index){
        auto& car=town.cars[index];
        ObserveTraffic(car.x,car.z);
        auto& beam=m_fragmentShadingData.vehicleBeams[index];
        beam[0]=car.x+car.dx*1.23f;
        beam[1]=car.y+.54f;
        beam[2]=car.z+car.dz*1.23f;
        beam[3]=4.f+SDL_atan2f(car.dz,car.dx);
    }
}
bool Direct3DRMSDL3GPURenderer::TrafficModel(const ActorTrack& a,D3DRMMATRIX4D& world)
{
    if(!town.active)return false;
    if(a.mode>=280){
        if(a.mode!=280){
            unsigned code=a.mode-281;
            if(int(code%3)!=town.aspect(code/6,(code/3)%2!=0))return false;
        }
        for(int i=0;i<12;i++)world[i/3][i%3]=a.poses[i];
        return true;
    }
    int k=(a.mode-220)/10,part=a.mode%10;
    auto& car=town.cars[k];
    if(part==2&&!town.brake)return false;
    if(part==3&&(car.turn>=0||!town.flash(k)))return false;
    if(part==4&&(car.turn<=0||!town.flash(k)))return false;
    if(part==5&&m_fragmentShadingData.skyTime[0]>=.2f)return false;
    D3DRMMATRIX4D root={{car.dz,0,-car.dx,0},{0,1,0,0},{car.dx,0,car.dz,0},{car.x,car.y,car.z,1}};
    D3DRMMATRIX4D local={};
    local[3][3]=1;
    for(int i=0;i<12;i++)local[i/3][i%3]=a.poses[i];
    if(part==1){
        float b=local[3][2]>0?SDL_clamp(car.steer,-.29f,.29f):0.f;
        float u=SDL_cosf(b),v=SDL_sinf(b),s=SDL_sinf(town.roll),c=SDL_cosf(town.roll);
        local[0][0]=u;local[0][2]=-v;
        local[1][0]=s*v;local[1][1]=c;local[1][2]=s*u;
        local[2][0]=c*v;local[2][1]=-s;local[2][2]=c*u;
        D3DRMMatrixMultiply(world,local,root);
    }else{
        float s=SDL_sinf(town.nod),c=SDL_cosf(town.nod);
        D3DRMMATRIX4D pitch={{1,0,0,0},{0,c,s,0},{0,-s,c,0},{0,.25f*(1-c),-.25f*s,1}},body;
        D3DRMMatrixMultiply(body,pitch,root);
        D3DRMMatrixMultiply(world,local,body);
    }
    return true;
}

