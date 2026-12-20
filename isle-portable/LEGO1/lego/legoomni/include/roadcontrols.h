#pragma once

#include "isle_actions.h"
#include <miniwin/RoomControls.h>
#include <SDL3/SDL_properties.h>
#include <SDL3/SDL_stdinc.h>

namespace RoadControls {
using Road = RoomControls::Road;

// The ISLE script uses separate presenters for paint variants, the hidden
// hand mask, both states of each switch, and both instruments. Keep one
// mapping for drawing, picking, and previewing the controller target.
struct Binding {
    int vehicle, armsControl, armsMask, hornUp, hornDown, infoUp, infoDown;
    int firstPanel, lastPanel, speed, fuel;
    bool matches(int id) const {
        return (id >= firstPanel && id <= lastPanel) || id == speed || id == fuel ||
               id == armsMask || (id >= hornUp && id <= hornDown) || id == infoUp || id == infoDown;
    }
    bool hit(const Road& road, int id, float x, float y, bool enabled) const {
        if (!road.active || vehicle != road.vehicle) return false;
        // Style:Map has no visible child while idle. The control itself
        // still checks its enabled state before it dispatches dismount.
        if (id == armsMask) return road.onHands(x,y);
        if (!enabled) return false;
        if (id == infoUp || id == infoDown) return road.info.contains(x,y);
        if (id == hornUp || id == hornDown) return road.horn.contains(x,y);
        return false;
    }
};

inline constexpr Binding bindings[] = {
    {Road::buggy, IsleScript::c_DuneCarArms_Ctl, IsleScript::c_DuneCarArms_Bitmap,
     IsleScript::c_DuneCarHornUp_Bitmap, IsleScript::c_DuneCarHornDown_Bitmap,
     IsleScript::c_DuneCarInfoUp_Bitmap, IsleScript::c_DuneCarInfoDown_Bitmap,
     IsleScript::c_DuneCarDashboard1_Bitmap, IsleScript::c_DuneCarDashboard6_Bitmap,
     IsleScript::c_DuneCarSpeedMeter, IsleScript::c_DuneCarFuelMeter},
    {Road::ambulance, IsleScript::c_AmbulanceArms_Ctl, IsleScript::c_AmbulanceArms_Mask_Bitmap,
     IsleScript::c_AmbulanceHornUp_Bitmap, IsleScript::c_AmbulanceHornDown_Bitmap,
     IsleScript::c_AmbulanceInfoUp_Bitmap, IsleScript::c_AmbulanceInfoDown_Bitmap,
     IsleScript::c_AmbulanceDashboard_Bitmap, IsleScript::c_AmbulanceDashboard_Bitmap,
     IsleScript::c_AmbulanceSpeedMeter, IsleScript::c_AmbulanceFuelMeter},
    {Road::tow, IsleScript::c_TowTrackArms_Ctl, IsleScript::c_TowTrackArms_Mask_Bitmap,
     IsleScript::c_TowHornUp_Bitmap, IsleScript::c_TowHornDown_Bitmap,
     IsleScript::c_TowInfoUp_Bitmap, IsleScript::c_TowInfoDown_Bitmap,
     IsleScript::c_TowTrackDashboard_Bitmap, IsleScript::c_TowTrackDashboard_Bitmap,
     IsleScript::c_TowSpeedMeter, IsleScript::c_TowFuelMeter}
};

inline const Binding* sprite(int id)
{
    for (const auto& binding : bindings) if (binding.matches(id)) return &binding;
    return nullptr;
}

inline float speedFraction(float velocity, float maximum)
{
    return maximum > 0.f ? SDL_fabsf(velocity) / maximum : 0.f;
}

inline void meters(float velocity, float speed, float fuel)
{
    const auto props = SDL_GetGlobalProperties();
    SDL_SetFloatProperty(props, "road.roll", velocity);
    SDL_SetFloatProperty(props, "road.speed", SDL_clamp(speed, 0.f, 1.f));
    SDL_SetFloatProperty(props, "road.fuel", SDL_clamp(fuel, 0.f, 1.f));
}

inline void horn(bool pressed)
{
    SDL_SetBooleanProperty(SDL_GetGlobalProperties(), "road.honk", pressed);
}

inline void enter(float fuel)
{
    meters(0.f, 0.f, fuel);
    horn(false);
}
} // namespace RoadControls
