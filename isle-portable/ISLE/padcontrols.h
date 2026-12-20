#pragma once

#include <SDL3/SDL.h>

// The game uses a 640 x 480 logical pointer, a relative look accumulator
// (degrees/radians) and a 0..100 navigation input. Keep those paths separate.
namespace IslandPad {
struct Stick {
    float x = 0, y = 0;

    static Stick Read(SDL_Gamepad* pad, SDL_GamepadAxis horizontal, SDL_GamepadAxis vertical)
    {
        const float x = SDL_GetGamepadAxis(pad, horizontal) / 32767.f;
        const float y = SDL_GetGamepadAxis(pad, vertical) / 32767.f;
        const float len = SDL_sqrtf(x*x + y*y);
        constexpr float dead = .18f;
        if (len <= dead) return {};
        const float value = SDL_min(1.f, (len-dead)/(.97f-dead));
        return {x*value/len, y*value/len};
    }

    float Length2() const { return x*x + y*y; }
};

struct Motion {
    int moveX = 50, moveY = 50;
    float yaw = 0, pitch = 0;
    float cursorX = 0, cursorY = 0;
};

// Fixed rooms retain the game's original interaction plane. The live world
// fills the whole display, including logical coordinates outside that plane.
inline void ClampPointer(float& x, float& y, int width, int height)
{
    if (width <= 0 || height <= 0) { width = 640; height = 480; }
    const float scale = SDL_min(width / 640.f, height / 480.f);
    const float halfW = width / (2.f * scale), halfH = height / (2.f * scale);
    x = SDL_clamp(x, 320.f - halfW, 319.f + halfW);
    y = SDL_clamp(y, 240.f - halfH, 239.f + halfH);
}

enum class Action { None, Press, Release, MenuBack, Back, Skip, Pause, Map, Level };
enum class PointerArt { Hidden, Standard, Locked };

// Keep keyboard holds independent of controller ownership and hot unplug.
struct ObjectiveKeys {
    bool left = false, right = false;

    bool Update(SDL_Keycode key, bool down)
    {
        if (key == SDLK_LCTRL) left = down;
        else if (key == SDLK_RCTRL) right = down;
        else return false;
        return true;
    }

    bool Held() const { return left || right; }
};

struct Controls {
    SDL_JoystickID id = 0;
    bool playing = false, manual = false, heldA = false, heldTrigger = false;
    static constexpr Uint64 holdMs = 180;
    bool northDown = false;
    Uint64 northStart = 0;

    bool Pointer() const { return !playing || manual; }
    bool Aiming() const { return id && !Pointer(); }
    bool Held() const { return heldA || heldTrigger; }
    bool ObjectiveHeld(Uint64 now) const { return northDown && now >= northStart && now - northStart >= holdMs; }

    // Keep center aiming available to A/RT even while the cursor is hidden.
    PointerArt Cursor(bool visible, bool speaking, bool blocked) const
    {
        if (!visible || (id && !Pointer())) return PointerArt::Hidden;
        return speaking && blocked ? PointerArt::Locked : PointerArt::Standard;
    }

    void Context(bool live, bool adoptPointer = false)
    {
        if (playing != live) {
            playing = live;
            // A as the first pad input can be a click on a visible mouse
            // pointer. Don't replace that pointer with the center first.
            manual = live && adoptPointer;
            northDown = false;
        }
    }

    // A and RT are two bindings for a single logical left button. A trigger
    // crosses separate press and release thresholds to avoid repeated clicks.
    Action Trigger(int value)
    {
        const bool before = Held();
        if (value >= 16000) heldTrigger = true;
        if (value <= 8000) heldTrigger = false;
        if (Held() == before) return Action::None;
        return Held() ? Action::Press : Action::Release;
    }

    Action Button(SDL_GamepadButton button, bool down, SDL_GamepadButton accept, Uint64 now = SDL_GetTicks())
    {
        if (button == accept) {
            const bool before = Held();
            heldA = down;
            if (Held() == before) return Action::None;
            return Held() ? Action::Press : Action::Release;
        }
        // Delay the tap action until release. A long press must never change
        // pointer mode, including when both events land in the same frame.
        if (button == SDL_GAMEPAD_BUTTON_NORTH) {
            if (down && playing && !northDown) {
                northDown = true;
                northStart = now;
            }
            else if (!down && northDown) {
                if (playing && !ObjectiveHeld(now)) manual = !manual;
                northDown = false;
            }
            return Action::None;
        }
        if (!down) return Action::None;
        switch (button) {
        case SDL_GAMEPAD_BUTTON_EAST:
        case SDL_GAMEPAD_BUTTON_SOUTH:
            if (!playing) return Action::MenuBack;
            northDown = false;
            manual = false;
            break;
        case SDL_GAMEPAD_BUTTON_DPAD_UP:
        case SDL_GAMEPAD_BUTTON_DPAD_DOWN:
        case SDL_GAMEPAD_BUTTON_DPAD_LEFT:
        case SDL_GAMEPAD_BUTTON_DPAD_RIGHT:
            northDown = false;
            if (playing) manual = true;
            break;
        case SDL_GAMEPAD_BUTTON_WEST: return Action::Skip;
        case SDL_GAMEPAD_BUTTON_LEFT_SHOULDER: return Action::Map;
        case SDL_GAMEPAD_BUTTON_BACK: northDown = false; return Action::Back;
        case SDL_GAMEPAD_BUTTON_START: northDown = false; return Action::Pause;
        case SDL_GAMEPAD_BUTTON_RIGHT_STICK: return Action::Level;
        default: break;
        }
        return Action::None;
    }

    Motion Sample(SDL_Gamepad* pad, float seconds, float sensitivity) const
    {
        Motion out;
        const float dt = SDL_clamp(seconds, 0.f, .05f);
        const Stick left = Stick::Read(pad, SDL_GAMEPAD_AXIS_LEFTX, SDL_GAMEPAD_AXIS_LEFTY);
        const Stick right = Stick::Read(pad, SDL_GAMEPAD_AXIS_RIGHTX, SDL_GAMEPAD_AXIS_RIGHTY);
        if (Pointer()) {
            Stick cursor = left.Length2() > right.Length2() ? left : right;
            const float speed = dt * 100 * sensitivity * (.2f + .8f * SDL_sqrtf(cursor.Length2()));
            const int dx = int(SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_RIGHT)) -
                           int(SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_LEFT));
            const int dy = int(SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_DOWN)) -
                           int(SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_UP));
            out.cursorX = dx ? dx * dt * 85 : cursor.x * speed;
            out.cursorY = dy ? dy * dt * 85 : cursor.y * speed;
        }
        else {
            out.moveX = SDL_lroundf(50.f + left.x * 50.f);
            out.moveY = SDL_lroundf(50.f + left.y * 50.f);
            const float gain = dt * (.36f + .64f * SDL_sqrtf(right.Length2()));
            out.yaw = right.x * gain * 112.f;
            out.pitch = -right.y * gain * 1.7f;
        }
        return out;
    }
};
} // namespace IslandPad
