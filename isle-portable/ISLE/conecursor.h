#pragma once

#include <SDL3/SDL.h>

// A single open-stud 1x1 cone. The red locked variant adds the station
// cone's square jumper. Both use the same stud and click point.
namespace ConeArt {
constexpr int size = 40, samples = 6, side = size * samples, hotX = 5, hotY = 5;

inline Uint32 Mix(Uint32 a, Uint32 b, float t)
{
    t = SDL_clamp(t, 0.f, 1.f);
    Uint32 c = 0;
    for (int shift = 0; shift <= 24; shift += 8) {
        float x = float((a >> shift) & 255u);
        float y = float((b >> shift) & 255u);
        c |= Uint32(x + t * (y - x) + .5f) << shift;
    }
    return c;
}

inline float Ellipse(float x, float radius)
{
    return .408f * SDL_sqrtf(SDL_max(0.f, radius*radius - x*x));
}

inline Uint32 Plastic(float u, bool red)
{
    // Translucent plastic is densest at grazing angles. The left white
    // strip is the key light, and the narrower right strip is rim light.
    Uint32 c = red ? Mix(0xffff4833, 0xffd50712, u+.48f)
                   : Mix(0xe327dfff, 0xaf0073fa, u+.48f);
    c = Mix(c, red ? 0xff820421 : 0xe60030ae, (u-.19f)*1.55f);
    c = Mix(c, red ? 0xffb3121c : 0xf803439f, (-u-.68f)*3.64f);
    c = Mix(c, red ? 0xffffa080 : 0xffb1faff, 1.f-SDL_fabsf(u+.53f)*5.5f);
    return Mix(c, red ? 0xffff6243 : 0xff60dfff, 1.f-SDL_fabsf(u-.87f)*10.f);
}

inline Uint32 Jumper(float x, float y)
{
    const float v = y - 20.4f;
    const float p = (4.42f*x - 3.6f*v) / 52.781f;
    const float q = (1.34f*x + 10.85f*v) / 52.781f;
    if (SDL_fabsf(p) <= 1.f && SDL_fabsf(q) <= 1.f) {
        if (p < -.92f || q < -.83f) return 0xffffa477;
        if (x*x + 4.7f*v*v < 72.f) return 0xff90051e;
        return Mix(0xffff5734, 0xffed0713, .55f + p*.45f);
    }
    if (SDL_fabsf(x) > 14.45f) return 0;
    const float edge = x < -7.25f ? -3.08f + (x+14.45f)*(8.84f/7.2f)
                                 : 5.76f - (x+7.25f)*(2.68f/21.7f);
    const float h = v - edge;
    if (h < 0 || h >= 3.65f) return 0;
    if (h > 2.62f) return h < 3.2f ? 0xff660820 : 0xffdc1326;
    if (h < .52f) return 0xffff9579;
    return x < -7.25f ? 0xfff81318 : 0xffab001c;
}

inline Uint32 Part(float x, float y, bool red)
{
    // Local y runs down the cone axis. Back and front halves of the
    // circular rims project to ellipses, also visible through the blue wall.
    const float ax = SDL_fabsf(x);
    const Uint32 light = red ? 0xffff9780 : 0xff91f8ff;
    const Uint32 dark = red ? 0xff770018 : 0xf000288a;
    const float top = Ellipse(x, 4.05f);
    if (ax <= 4.05f && SDL_fabsf(y) <= top) {
        if (ax < 2.60f && SDL_fabsf(y) < Ellipse(x, 2.60f))
            return Mix(dark, red ? 0xffd52216 : 0xff1395ff, y+.12f);
        return Mix(0xffffffff, light, y+.55f);
    }
    if (ax <= 4.05f && y > top && y <= 3.15f+top)
        return y > 2.62f+top ? dark : Plastic(x/4.05f,red);
    if (ax <= 4.72f && SDL_fabsf(y-3.38f) <= Ellipse(x,4.72f))
        return light;
    const float lip = Ellipse(x,7.44f);
    const float radius = 4.72f + (y-3.38f)*.1811f;
    if (y >= 3.38f && ax <= SDL_min(7.44f,radius) && y <= 18.4f + lip) {
        const float u = x/SDL_min(7.44f,radius);
        Uint32 c = Plastic(u,red);
        if (!red) {
            c = Mix(c,0xd10053ce,.47f*SDL_clamp((7.4f-y)*.6f,0.f,1.f));
            c = Mix(c,0xe91ce9ff,.7f*SDL_clamp((y-12.f)*.14f,0.f,1.f));
            c = Mix(c,0xf2003fbe,.56f*SDL_max(0.f,1.f-SDL_fabsf(y-17.65f+lip)*.66f));
        }
        if (y > 17.68f+lip) return dark;
        if (SDL_fabsf(u+.51f)<.13f && ((y>6.65f && y<10.58f)||(y>11.36f && y<12.48f)))
            return 0xffffffff;
        return c;
    }
    if (ax <= 7.78f) {
        const float rim = Ellipse(x, 7.78f);
        if (y >= 18.4f-rim && y <= 20.4f+rim) {
            if (y > 19.68f+rim) return dark;
            return y < 19.1f+rim ? light : Plastic(x/7.78f,red);
        }
    }
    return red ? Jumper(x,y) : 0;
}

inline void Draw(Uint32* argb, bool locked = false)
{
    Uint32 art[side*side] = {};
    // Keep the larger traffic base inside the cursor bounds. The free
    // cone uses that extra room for a slightly larger, more legible stud.
    const float scale = (locked ? 1.f : 1.23f) * .70710678f;
    for (int j = 0; j < side; j++) {
        for (int i = 0; i < side; i++) {
            float x = (i+.5f)/samples - 7.2f;
            float y = (j+.5f)/samples - 7.2f;
            art[j*side+i] = Part((x-y)*.5f/scale, (x+y)*.5f/scale, locked);
        }
    }
    // A narrow two-tone silhouette stays legible over snow, ocean and
    // dark rooms. Reserve two unused alpha values while dilating the mask.
    constexpr int radius = 10;
    constexpr Uint32 trim = 1, ink = 2;
    for (int j=1; j<side-1; j++) {
        for (int i=1; i<side-1; i++) {
            const int k = j*side+i;
            if (art[k] <= ink) continue;
            if (art[k-1]>ink && art[k+1]>ink && art[k-side]>ink && art[k+side]>ink) continue;
            for (int v=-radius; v<=radius; v++) {
                if (j+v<0 || j+v>=side) continue;
                for (int u=-radius; u<=radius; u++) {
                    const int d = u*u+v*v;
                    if (d > radius*radius || i+u<0 || i+u>=side) continue;
                    auto& pixel = art[k+v*side+u];
                    if (!pixel || pixel==ink) pixel = d <= 26 ? trim : ink;
                }
            }
        }
    }
    // Coverage is integrated in premultiplied space, then converted back
    // to the straight-alpha ARGB8888 expected by SDL_CreateColorCursor.
    for (int y=0; y<size; y++) {
        for (int x=0; x<size; x++) {
            Uint32 r=0, g=0, b=0, a=0;
            for (int j=0; j<samples; j++) {
                for (int i=0; i<samples; i++) {
                    Uint32 c=art[(y*samples+j)*side+x*samples+i];
                    if (c==trim) c=0xffffffff;
                    if (c==ink) c=0xf0182442;
                    const Uint32 weight=c>>24;
                    r += weight*((c>>16)&255); g += weight*((c>>8)&255);
                    b += weight*(c&255); a += weight;
                }
            }
            const Uint32 alpha = (a+samples*samples/2)/(samples*samples);
            argb[y*size+x] = alpha ? (alpha<<24)|((r/a)<<16)|((g/a)<<8)|(b/a) : 0;
        }
    }
}
} // namespace ConeArt

inline SDL_Cursor* ConeCursor(bool locked = false)
{
    constexpr int size = ConeArt::size;
    Uint32 pixels[size*size];
    ConeArt::Draw(pixels,locked);
    SDL_Surface* surface = SDL_CreateSurfaceFrom(size,size,SDL_PIXELFORMAT_ARGB8888,pixels,size*sizeof(Uint32));
    if (surface) {
        SDL_Cursor* cursor = SDL_CreateColorCursor(surface,ConeArt::hotX,ConeArt::hotY);
        SDL_DestroySurface(surface);
        if (cursor) return cursor;
    }
    return SDL_CreateSystemCursor(locked ? SDL_SYSTEM_CURSOR_NOT_ALLOWED : SDL_SYSTEM_CURSOR_DEFAULT);
}
