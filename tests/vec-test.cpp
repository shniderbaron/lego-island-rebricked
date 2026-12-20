// SPDX-License-Identifier: GPL-3.0-only
#include <vec.h>
#include <array>
#include <cassert>
#include <cstdio>
#include <cmath>
#include <random>

template<class V>
void check3(const V& actual, double x, double y, double z)
{
    assert(std::abs(actual[0] - x) < 1.e-6);
    assert(std::abs(actual[1] - y) < 1.e-6);
    assert(std::abs(actual[2] - z) < 1.e-6);
}

template<class M>
void identity4(const M& actual)
{
    for (int i=0;i<4;++i)
        for (int j=0;j<4;++j)
            assert(std::abs(actual[i][j] - double(i==j)) < 1.e-10);
}

struct MatView {
    float (*data)[4];
    float* operator[](int i) {return data[i];}
    const float* operator[](int i) const {return data[i];}
};

int main()
{
    const int hi[] = {100000, 7}, lo[] = {-100000, 6};
    assert(DISTSQRD2(hi,lo)==40000000001.);
    assert(NORMSQRD2(hi)==10000000049.);
    float a[] = {1,2,3,77};
    std::array<double,3> b{3,4,5};
    assert(NORMSQRD3(a)==14.);
    assert(DISTSQRD3(a,b)==12.);
    VPV3(a,a,b);check3(a,4,6,8);
    VMV3(b,a,b);check3(b,1,2,3);
    VXS3(b,b,2.0f);check3(b,2,4,6);
    VDS3(b,b,2.0);check3(b,1,2,3);
    LERP3(a,a,b,0.25f);check3(a,3.25,5,6.75);
    LERP3(b,a,b,0.0);check3(b,3.25,5,6.75);
    assert(a[3]==77);
    SET4from3(a,a,1);assert(a[3]==1);
    double xyz[] = { EXPAND3(a) };
    double xyzw[] = { EXPAND4(a) };
    check3(xyz,3.25,5,6.75);assert(xyzw[3]==1);
    FILLVEC3(a,3.14);check3(a,3.14,3.14,3.14);
    ZEROVEC3(a);check3(a,0,0,0);assert(a[3]==1);
    int vals[]={1,2,3,4,5};
    SET3(vals+1,vals);check3(vals+1,1,2,3);assert(vals[4]==5);
    float x[] = {1,0,0}, y[] = {0,1,0};
    VXV3(x,x,y);check3(x,0,0,1);
    VXV3(y,x,y);check3(y,-1,0,0);
    float r[3][3];
    IDENTMAT3(r);
    VXM3(y,y,r);check3(y,-1,0,0);
    r[0][0]=r[2][2]=0;r[0][2]=-1;r[2][0]=1;
    VXM3(y,y,r);check3(y,0,0,1);
    float vals4[4][4]; MatView m{vals4};
    IDENTMAT4(m);identity4(m);
    SET4from3(m[3],b,1);
    V3XM4(y,y,m);check3(y,3.25,5,7.75);
    INVERTMAT4d(m,m);
    V3XM4(y,y,m);check3(y,0,0,1);
    double pivot[][4]={{0,0,1,0},{0,1,0,0},{-1,0,0,0},{4,7,9,1}};
    double inv[4][4]; INVERTMAT4d(inv,pivot);
    V3XM4(y,y,pivot);check3(y,3,7,9);
    V3XM4(y,y,inv);check3(y,0,0,1);
    MXM4(inv,pivot,inv);identity4(inv);
    double singular[4][4]{};
    INVERTMAT4d(singular,singular);identity4(singular);
    std::mt19937 rng(7);
    std::uniform_real_distribution<double> draw(-1.,1.);
    for (int n=0;n<10000;++n) {
        double base[4][4], tmp[4][4];
        for(int i=0;i<4;++i)
            for(int j=0;j<4;++j)
                base[i][j]= draw(rng)+(i==j?5:0);
        if(n%2)std::swap(base[0],base[1]);
        SETMAT4(inv,base);
        INVERTMAT4d(inv,inv);
        SETMAT4(tmp,base);MXM4(tmp,tmp,inv);identity4(tmp);
        SETMAT4(tmp,base);MXM4(tmp,inv,tmp);identity4(tmp);
    }
    std::puts("PASS: all 23 operations. Borrowed rows, mixed types, in-place and overlapping writes, affine transforms, pivots, singular fallback and 10000 two-sided inverse checks.");
}
