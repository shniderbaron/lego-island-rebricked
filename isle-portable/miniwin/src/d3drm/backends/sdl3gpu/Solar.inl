void Direct3DRMSDL3GPURenderer::Solar(const D3DRMMATRIX4D& cam)
{
    auto& f=m_fragmentShadingData;
    auto props=SDL_GetGlobalProperties();
    const Uint64 ticks=SDL_GetTicks();
    static Uint64 last=ticks;
    static float hour=10.f;
    const float dt=SDL_min(.10f,(ticks-last)*.001f);
    last=ticks;
    const bool intro=SDL_GetFloatProperty(props,"rebrick.time",-1.f)>=0.f;
    if(!intro&&!SDL_GetBooleanProperty(props,"sun.paused",false)&&!SDL_GetBooleanProperty(props,"isle.fixed",true))
        hour=SDL_fmodf(hour+dt/30.f,24.f);
    const float set=SDL_GetFloatProperty(props,"sun.preset",-1.f);
    if(set>=0.f){hour=set; SDL_SetFloatProperty(props,"sun.preset",-1.f);}
    const float clock=SDL_GetFloatProperty(props,"sun.shot",intro?10.35f:hour);
    const float a=clock*.261799388f;
    const float e=-SDL_cosf(a);
    float x=SDL_sinf(a),y=SDL_max(.11f,e*.92f),z=-.415f;
    if(e<-.125f){x=-x;y=SDL_max(.12f,-e*.81f);z=.47f;}
    const float norm=1.f/SDL_sqrtf(x*x+y*y+z*z);
    f.sunlight[0]=x*norm;f.sunlight[1]=y*norm;f.sunlight[2]=z*norm;f.sunlight[3]=clock;
    f.skyTime[0]=e;f.skyTime[1]=SDL_sinf(a);f.skyTime[2]=(SDL_GetBooleanProperty(props,"isle.race",false) ||
                    SDL_GetNumberProperty(props,"view.cockpit",0)==2)?1.f:0.f;
    f.skyTime[3]=0;
    // One origin and yaw per vehicle. The first five slots are reserved
    // for the town fleet, the remaining nine for native vehicle bodies.
    // Yaw is offset by four so zero is always an unused slot.
    nativeBeams=0;
    SDL_memset(f.vehicleBeams,0,sizeof(f.vehicleBeams));
}
