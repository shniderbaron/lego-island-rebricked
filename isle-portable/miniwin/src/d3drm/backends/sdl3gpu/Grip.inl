// Solve from the steering tangent at the palm back to the actual shoulder pivot.
auto unit=[](float* v){
    float inv=1.f/SDL_sqrtf(SDL_max(1.e-8f,v[0]*v[0]+v[1]*v[1]+v[2]*v[2]));
    for(int j=0;j<3;++j)v[j]*=inv;
};
auto cross=[](float* v,const float* a,const float* b){
    for(int j=0;j<3;++j)v[j]=a[(j+1)%3]*b[(j+2)%3]-a[(j+2)%3]*b[(j+1)%3];
};
auto hold=[&](int side,const D3DRMMATRIX4D& torso,D3DRMMATRIX4D palm,float size=1.f){
    if(!bone[4+side] || !bone[6+side])return;
    const float sign=side?1.f:-1.f;
    D3DRMMATRIX4D shoulder,cancel,hand;
    D3DRMMatrixMultiply(shoulder,bind[4+side],torso);
    float toward[3];
    for(int j=0;j<3;++j)toward[j]=shoulder[3][j]+sign*.066f*shoulder[0][j]-palm[3][j];
    cross(palm[2],palm[0],toward);
    unit(palm[2]);
    cross(palm[1],palm[2],palm[0]);
    for(int j=0;j<3;++j)palm[3][j]+=.158f*size*palm[1][j]-sign*.018f*size*palm[0][j];
    // Undo the splay baked into walkingRig._clip before seating its socket.
    pose(cancel,0,0,0,0,0,sign*.39f);
    D3DRMMatrixMultiply(hand,cancel,palm);
    for(int row=0;row<3;++row)for(int j=0;j<3;++j)hand[row][j]*=size;
    submit(*bone[6+side],hand);

    // walkingRig._sleeve is lofted in the resting wrist's basis. Map that
    // basis from this wrist to this shoulder, stretching only along the arm.
    const auto& wrist=bind[6+side];
    const auto& arm=bind[4+side];
    D3DRMMATRIX4D axis,inv={},model;
    memcpy(axis,palm,sizeof(axis));
    const float length=side?.281f:.278f;
    const float bend=side?-.088f:-.069f;
    for(int j=0;j<3;++j)axis[1][j]=toward[j]-.158f*size*palm[1][j]+sign*.018f*size*palm[0][j];
    cross(axis[2],palm[0],axis[1]);unit(axis[2]);
    cross(axis[0],axis[1],axis[2]);unit(axis[0]);
    for(int j=0;j<3;++j)axis[1][j]=(axis[1][j]-bend*axis[2][j])/length;
    for(int j=0;j<3;++j){
        axis[0][j]*=size;
        axis[2][j]*=size;
        for(int k=0;k<3;++k){
            for(int i=0;i<3;++i)inv[j][k]+=arm[j][i]*wrist[k][i];
            inv[3][j]+=(arm[3][k]-wrist[3][k])*wrist[j][k];
        }
    }
    inv[3][3]=1;
    D3DRMMatrixMultiply(model,inv,axis);
    submit(*bone[4+side],model);
};
