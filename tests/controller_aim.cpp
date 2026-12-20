// Run from the source root after a Windows release build, in a VS developer shell.
// cl /nologo /std:c++17 /EHsc /ISDL/include /Iisle-portable/miniwin/include /Iisle-portable/LEGO1/lego/legoomni/include/actions /Fe:release/controller_aim.exe /Fo:release/controller_aim.obj tests/controller_aim.cpp release/_deps/sdl3-build/SDL3.lib
// release\controller_aim.exe
#include "../isle-portable/ISLE/padcontrols.h"
#include "../isle-portable/miniwin/include/miniwin/RoomControls.h"
#include "../isle-portable/LEGO1/lego/legoomni/include/roadcontrols.h"

#include <cassert>
#include <cstdio>

int main()
{
    using namespace IslandPad;
    constexpr auto accept = SDL_GAMEPAD_BUTTON_SOUTH;
    Controls pad;
    pad.id = 1;
    pad.Context(true, true);
    assert(pad.Pointer() && !pad.Aiming());
    assert(pad.Button(accept, true, accept, 100) == Action::Press);
    assert(pad.Button(accept, false, accept, 150) == Action::Release);
    pad.Button(SDL_GAMEPAD_BUTTON_EAST, true, accept, 200);
    assert(pad.Aiming() && !pad.Pointer());
    // A + RT share one logical click. Trigger jitter must not double fire.
    assert(pad.Button(accept, true, accept, 250) == Action::Press);
    assert(pad.Trigger(20000) == Action::None);
    assert(pad.Button(accept, false, accept, 300) == Action::None);
    assert(pad.Trigger(11000) == Action::None);
    assert(pad.Trigger(0) == Action::Release);
    pad.Button(SDL_GAMEPAD_BUTTON_NORTH, true, accept, 400);
    pad.Button(SDL_GAMEPAD_BUTTON_NORTH, false, accept, 450);
    assert(pad.Pointer() && !pad.Aiming());
    pad.Context(false);
    assert(pad.Pointer() && !pad.Aiming());

    // Moving grips can land outside the original 4:3 interaction plane.
    RoomControls::Bicycle bike;
    bike.active = true;
    bike.hands[0] = {nullptr, -90, 397, 16, 12};
    bike.hands[1] = {nullptr, 705, 397, 16, 12};
    for (const auto& hand : bike.hands) {
        float x = hand.x, y = hand.y;
        ClampPointer(x, y, 1920, 1080);
        assert(bike.onHands(x, y));
        ClampPointer(x, y, 640, 480);
        assert(x >= 0 && x < 640 && !bike.onHands(x, y));
    }
    assert(!bike.onHands(320, 240));
    bike.active = false;
    assert(!bike.onHands(-90, 397));
    // Check the original action binding after a pan, including a disabled
    // one-state arm mask. A stale target must not steal an unrelated click.
    for (const auto& binding : RoadControls::bindings) {
        RoomControls::Road road;
        road.vehicle = binding.vehicle;
        road.hands[0] = {nullptr, 252, 411, 23, 23};
        road.hands[1] = {nullptr, 388, 411, 23, 23};
        road.horn = {nullptr, 320, 395, 21, 21};
        road.info = {nullptr, 522, 430, 20, 20};
        assert(!binding.hit(road, binding.infoUp, 522, 430, true));
        road.active = true;
        assert(binding.hit(road, binding.infoUp, 522, 430, true));
        assert(!binding.hit(road, binding.infoUp, 522, 430, false));
        assert(binding.hit(road, binding.hornUp, 320, 395, true));
        assert(!binding.hit(road, binding.armsMask, 320, 395, false));
        assert(binding.hit(road, binding.armsMask, 252, 411, false));
        assert(binding.hit(road, binding.armsMask, 388, 411, false));
        road.horn.y = 280;
        assert(!binding.hit(road, binding.hornUp, 320, 395, true));
        assert(binding.hit(road, binding.hornDown, 320, 280, true));
        assert(!binding.hit(road, binding.speed, 320, 280, true));
        road.vehicle = 0;
        assert(!binding.hit(road, binding.hornUp, 320, 280, true));
    }
    std::puts("PASS controller handoff, aim, pointer, widescreen grips and road controls");
}
