#pragma once

// One stack-owned snapshot during a video tick. IDs refer to the first
// bitmap of an original control, not the currently selected animation cel.
struct RoomControls {
    struct Key { int x=0,y=0,w=0,h=0,choice=0; bool enabled=false; };
    // A switch is described by its actual molded face in presenter space.
    // The drawing and the input manager consume the same footprint. Only
    // simple circular controls opt in. Multi-cell puzzles keep native masks.
    struct Mount {
        const void* control=nullptr;
        float x=0,y=0,rx=0,ry=0;
        bool contains(float px,float py) const {
            if(rx<=0 || ry<=0)return false;
            const float u=(px-x)/rx, v=(py-y)/ry;
            return u*u+v*v<=1.f;
        }
    };
    struct Targets {
        Mount buttons[16]{};
        int size=0;
    };
    static Targets& live(){
        static Targets t;
        return t;
    }
    // Native skate action 195 belongs to the visible hand. Project its
    // socket and cuff into the same coordinates as a normal mouse event.
    struct Grip {
        Mount palm{}, stem{}, cuff{};
        bool contains(float x,float y) const {
            return palm.contains(x,y)||stem.contains(x,y)||cuff.contains(x,y);
        }
    };
    static Grip& skating(){
        static Grip g;
        return g;
    }
    const void* controls[400]{};
    Targets anchors{};
    Key keys[400]{};
    int owner[400]{};
    int room=0, over=0, pointerX=-1, pointerY=-1, cell=0, sprite=-1;
    bool held=false, painted=false, modeled[400]{};
};