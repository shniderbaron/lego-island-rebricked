#pragma once

#include <SDL3/SDL.h>
#include <stdint.h>

typedef float Matrix3x3[3][3];

struct FColor {
	float r, g, b, a;
};

struct Appearance {
	SDL_Color color;
	float shininess;
	uint32_t textureId;
	uint32_t flat;
    char label[50]{};
    char paint[50]{};
    int finish=0;
    // Positive on the first material, negative on remaining LOD groups.
    int castReplacement=0;
};

// Match shopWindows.py. A separate fitting kit rides each real building ROI
// so the contents follow it when the Brickster takes the building away.
inline unsigned BuildingFitout(const char* name)
{
    switch (*name) {
        case 'p': return !SDL_strcmp(name,"post")?190:!SDL_strcmp(name,"ps-main")?197:0;
        case 's': return !SDL_strcmp(name,"store")?191:0;
        case 'h': return !SDL_strcmp(name,"haus1")?192:!SDL_strcmp(name,"haus2")?193:
                         !SDL_strcmp(name,"haus3")?194:0;
        case 'b': return !SDL_strcmp(name,"bank")?195:0;
        case 'm': return !SDL_strcmp(name,"medical")?196:0;
        case 'i': return !SDL_strcmp(name,"infocen")?198:0;
        default: return 0;
    }
}

// The disc's bright blue is glass. The bank's twelve west panes are a
// separate dark group. Never retag dark framing, roofing or printed bars.
inline void SetBuildingGlazing(Appearance& a,unsigned fitout,size_t vertices,size_t indices)
{
    if (a.paint[0]) return;
    const auto& c=a.color;
    if (c.b!=255 && c.b!=140) return;
    if (!fitout && SDL_strcmp(a.label,"gas") && SDL_strcmp(a.label,"medoor")) return;
    if (c.r==69 && c.g==91 && c.b==255) a.finish=42;
    else if (c.r==0 && c.g==84 && c.b==140) {
        if (fitout==195 && vertices==48 && indices==72) a.finish=42;
        else a.finish=fitout==193?13:16;
    }
}

struct ViewportTransform {
	float scale;
	float offsetX;
	float offsetY;
};
