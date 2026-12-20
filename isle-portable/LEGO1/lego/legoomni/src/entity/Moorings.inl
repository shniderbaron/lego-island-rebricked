// The scenery has no native path actors. Resolve only the rider's horizontal
// motion, before the regular boundary checks. Each hull is a capsule along
// its keel, including the variation from pitch and roll.
#include <cmath>
namespace Harbor {
struct Berth { float x,z,yaw,halfLength,halfBeam; };
static constexpr Berth berths[]={
#include "Berths.inl"
};
static void Slide(float x,float z,float& toX,float& toZ)
{
    float dx=toX-x,dz=toZ-z;
    const float dist=std::sqrt(dx*dx+dz*dz);
    if(dist<.00001f)return;
    // Substeps prevent a hitch or a fast reverse from skipping a narrow hull.
    const int steps=1+int(dist/.16f);
    dx/=steps;dz/=steps;
    for(int j=0;j<steps;j++){
        float px=x+dx,pz=z+dz;
        for(auto& m:berths){
            const float reach=m.halfLength+1.84f;
            if(std::fabs(px-m.x)>reach || std::fabs(pz-m.z)>reach)continue;
            float sx=std::cos(m.yaw),sz=std::sin(m.yaw);
            float span=m.halfLength-m.halfBeam;
            float k=(x-m.x)*sx+(z-m.z)*sz;
            k=k>span?span:(k<-span?-span:k);
            float nx=x-m.x-k*sx,nz=z-m.z-k*sz;
            float d=std::sqrt(nx*nx+nz*nz);
            if(d<.0001f)continue;
            nx/=d;nz/=d;
            float allowed=d-m.halfBeam-1.78f;
            // Project tiny accumulated roundoff back to the surface. If a
            // saved position starts inside the radius, ease it out gradually.
            if(allowed<-.02f)allowed=-.02f;
            float inward=(x-px)*nx+(z-pz)*nz;
            if(inward>allowed){
                px+=(inward-allowed)*nx;
                pz+=(inward-allowed)*nz;
            }
        }
        x=px;z=pz;
    }
    toX=x;toZ=z;
}
}
