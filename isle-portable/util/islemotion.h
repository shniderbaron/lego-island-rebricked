#pragma once
#include <cmath>

// Integrate speed exactly across a linear ramp, including time spent at the target.
namespace IsleMotion {
inline float Ramp(float& speed, float target, float rate, float dt)
{
    if (dt <= 0) return 0;
    float d = target - speed;
    if (rate <= 0 || d == 0) return dt * speed;
    float t = std::fabs(d) / rate;
    if (t > dt) t = dt;
    const float before = speed;
    speed = t < dt ? target : speed + std::copysign(rate * t, d);
    return (before + speed) * 0.5f * t + speed * (dt - t);
}
inline float Turn(float& bank, float axis, float degreesPerSecond, float dt)
{
    // Store a speed, never a per-frame angle. The vehicle lean reads this value too.
    const float target = 12.0f * axis;
    float ramp = (target == 0 || target * bank < 0) ? 0.052f : 0.115f;
    return Ramp(bank, target, 12.0f / ramp, dt) * (degreesPerSecond / 12.0f);
}

// Round off the ends of a steering ramp. Symmetry preserves both its duration
// and the total angle swept, including a short frame at the end of the ramp.
namespace Steering {
constexpr double edge = 0.16;
constexpr double length = 1.0 + edge;
inline double Phase(double speed)
{
    if (speed <= 0) return 0;
    if (speed >= 1) return length;
    if (speed < edge/2) return std::sqrt(2*edge*speed);
    if (speed > 1-edge/2) return length-std::sqrt(2*edge*(1-speed));
    return speed+edge/2;
}
inline double Speed(double phase)
{
    if (phase < edge) return phase*phase/(2*edge);
    const double tail = length-phase;
    if (tail < edge) return 1-tail*tail/(2*edge);
    return phase-edge/2;
}
inline double Area(double phase)
{
    if (phase < edge) return phase*phase*phase/(6*edge);
    const double tail = length-phase;
    if (tail < edge) return phase-length/2+tail*tail*tail/(6*edge);
    return (phase*phase-edge*phase+edge*edge/3)/2;
}
}

inline float VehicleTurn(float& bank, float axis, float degreesPerSecond, float dt)
{
    if (dt <= 0) return 0;
    // The actual turn rate remains the sole state. Don't leave a filtered
    // target behind on a vehicle change, race jump, or camera transition.
    double from = Steering::Phase(std::fabs(double(bank))/12);
    double to = Steering::Phase(std::fabs(double(axis)));
    double remaining = dt, integral = 0;
    if (bank*axis < 0) {
        // Split the step at neutral. Otherwise a slow frame carries the fast
        // release rate into the opposite turn, making reversals inconsistent.
        const double release = 0.052/Steering::length;
        if (remaining < from*release) {
            axis = 0;
            to = 0;
        } else {
            integral = std::copysign(Steering::Area(from)*release, bank);
            remaining -= from*release;
            from = 0;
            bank = 0;
        }
    }
    const double ramp = (axis == 0 ? 0.052 : 0.115)/Steering::length;
    const double duration = std::fabs(to-from)*ramp;
    const bool done = remaining >= duration;
    const double end = done ? to : from + std::copysign(remaining/ramp, to-from);
    const double sign = axis == 0 ? bank : axis;
    integral += std::copysign(std::fabs(Steering::Area(end)-Steering::Area(from))*ramp, sign);
    if (done) integral += (remaining-duration)*axis;
    bank = done ? 12.f*axis : float(std::copysign(12*Steering::Speed(end), sign));
    return float(integral*degreesPerSecond);
}

// Advance along the middle of the turn, keeping the original signed travel
// and the surface tangent. Using only the previous heading adds a frame of
// understeer that grows with speed, especially in flight.
inline void VehicleStep(float* delta, const float* dir, const float* next, const float* up, float travel)
{
    const float normal = next[0]*up[0]+next[1]*up[1]+next[2]*up[2];
    float length2 = 0;
    for (int i = 0; i < 3; ++i) {
        delta[i] = dir[i] + next[i] - normal*up[i];
        length2 += delta[i]*delta[i];
    }
    if (length2 < 1e-8f) {
        for (int i = 0; i < 3; ++i) delta[i] = dir[i]*travel;
        return;
    }
    const float scale = travel/std::sqrt(length2);
    for (int i = 0; i < 3; ++i) delta[i] *= scale;
}

inline float VehicleLean(float turn, float speed, float limit, float ratio)
{
    return (speed > 0 && limit > 0 && ratio != 0) ? -(turn/(limit*ratio)*speed) : 0.f;
}
inline float Delta(int now, int then)
{
    if (now <= then) return 0.0f;
    double diff = double(now) - double(then);
    return float(diff > 50.0 ? 50.0 : diff) * 0.001f;
}
}
