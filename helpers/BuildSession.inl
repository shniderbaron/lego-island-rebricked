// Both tools drive their own hidden SDL instance and temporary save folder.
// Replay just the tower gestures that enter the island. These mouse events
// go to the local input queue and never touch the desktop pointer.
{
    const auto rb = SDL_GetGlobalProperties();
    const Uint64 clockMs = SDL_GetTicks();
    static Uint64 launched = clockMs, ready = 0;
    static unsigned next = 0;
    if (SDL_GetBooleanProperty(rb, "film.done", false) || clockMs - launched > 104000) {
        g_closed = TRUE;
        return true;
    }
    if (GetGameStarted() && !SDL_GetNumberProperty(rb, "film.run", 0)) {
        if (!ready) ready = clockMs;
        enum Action { Skip, Press, Move, Release, Capture };
        struct Step { Uint64 when; Action action; int x, y; };
        // The book contains the temporary player written by BuildWorld.py.
        static constexpr Step events[] = {
            {650, Skip, 0, 0}, {2500, Skip, 0, 0},
            {3650, Press, 322, 306}, {3770, Release, 322, 306},
            {9100, Press, 520, 162}, {9240, Release, 520, 162},
            {15300, Skip, 0, 0},
            {16700, Press, 322, 104}, {16800, Move, 320, 118},
            {16900, Move, 315, 160}, {17000, Move, 312, 205},
            {17300, Release, 312, 205}, {29600, Capture, 0, 0}
        };
        if (next < SDL_arraysize(events) && clockMs - ready >= events[next].when) {
            const auto step = events[next++];
            if (step.action == Capture) {
                SDL_SetNumberProperty(rb, "film.run", 1);
            }
            else if (step.action == Move) {
                InputManager()->QueueEvent(c_notificationMouseMove,
                    LegoEventNotificationParam::c_lButtonState, step.x, step.y, 0);
            }
            else {
                SDL_Event event = {};
                if (step.action == Skip) {
                    event.type = SDL_EVENT_KEY_DOWN;
                    event.key.key = SDLK_SPACE;
                    event.key.down = true;
                    event.key.windowID = SDL_GetWindowID(window);
                }
                else {
                    const bool press = step.action == Press;
                    event.type = press ? SDL_EVENT_MOUSE_BUTTON_DOWN : SDL_EVENT_MOUSE_BUTTON_UP;
                    event.button.button = SDL_BUTTON_LEFT;
                    event.button.down = press;
                    event.button.windowID = SDL_GetWindowID(window);
                    int w, h;
                    SDL_GetWindowSize(window, &w, &h);
                    const float scale = SDL_min(w / 640.f, h / 480.f);
                    event.button.x = (w - 640 * scale) * .5f + step.x * scale;
                    event.button.y = (h - 480 * scale) * .5f + step.y * scale;
                }
                SDL_PushEvent(&event);
            }
        }
    }
}
