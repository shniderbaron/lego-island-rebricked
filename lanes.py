"""A right-hand traffic shuttle over the flat two-lane street plates.

Coordinates are from isle_hi and the dashed centre line in roadInk. Follow
the bends by offsetting the *smoothed* road spine, preserving both lanes
through the pizzeria S and the beach turn. No overlap with the forecourt,
the single-lane coastal route or the raised section beyond the skateboard.
"""
import numpy as np
from math import pi

# Perpendicular approaches, facing their traffic. Last field selects the
# beach T (0) or the four-way by the Octan station (1).
crossSignals = [(-.97, 0., -41.59, 0., 0),
                (21.96, 0., -19.80, -pi/2., 1),
                (30.53, 0., -12.89, pi/2., 1)]


def _sample(points, n):
    length = np.r_[0., np.linalg.norm(np.diff(points, axis=0), axis=1).cumsum()]
    return np.stack([np.interp(np.linspace(0., length[-1], n), length, a)
                     for a in np.array(points).T], axis=1)


def _round(points, width, mode="edge"):
    span = np.arange(-4*width, 4*width+1)
    weights = np.exp(-.5 * (span / width)**2)
    weights /= weights.sum()
    return np.stack([np.convolve(np.pad(a, 4*width, mode), weights, "valid")
                     for a in points.T], axis=1)


def course():
    """Return equally spaced (x,y,z,turn) poses and (index,x,y,z,yaw) lights.

    Pose 0 follows the skateboard turnaround, heading towards the pizzeria.
    Positive turn signals point right. Signal indices mark a stopped car's
    centre, poles are at the kerb and their lens points along (sin,cos).
    """
    bends = [(-38., -56.69), (-25.92, -56.69), (-22.18, -54.70),
             (-19.79, -49.05), (-15.78, -46.56), (22.76, -46.56)]
    # Quarter circle at the T where two-lane paving becomes the coast road.
    bends.extend((22.76 + 3.55 * np.sin(a), -43.01 - 3.55 * np.cos(a))
                 for a in np.linspace(0., pi/2., 81)[1:])
    bends.append((26.31, -3.))
    mid = _round(_sample(bends, 11001), 122)
    mid = mid[(mid[:, 0] >= -33.16) & (mid[:, 1] <= -6.79)]
    mid[0, 0], mid[-1, 1] = -33.16, -6.79
    delta = np.gradient(mid, axis=0)
    # The game's positive Z view has positive X to the right.
    normal = delta[:, [1, 0]] * [1., -1.] / np.linalg.norm(delta, axis=1)[:, None]
    radius = 1.32
    a = np.linspace(0., pi, 441)[1:-1, None]
    raw = np.concatenate([mid + normal * radius,
                          mid[-1] + radius * np.hstack([np.cos(a), np.sin(a)]),
                          (mid - normal * radius)[::-1],
                          mid[0] + radius * np.hstack([-np.sin(a), np.cos(a)])])
    # Smooth curvature changes entering and exiting the two left U-turns.
    closed = _sample(np.vstack([raw, raw[0]]), 20481)[:-1]
    closed = _round(closed, 24, "wrap")
    poses = _sample(np.vstack([closed, closed[0]]), 2049)[:-1]

    def index(x, z):
        return int(np.argmin(np.sum((poses - [x, z])**2, axis=1)))

    turn = np.zeros(len(poses), dtype=int)
    turn[index(17.2,-47.88):index(27.63,-42.)] = -1
    turn[index(27.63,-10.85):index(24.99,-7.12)] = -1
    turn[index(24.99,-37.):index(21.94,-45.24)] = 1
    turn[index(-28.,-55.37):] = -1
    lights = [(index(-4.15,-47.88), -2.72, 0., -49.72, -pi/2.),
              (index(27.63,-21.42), 29.70, 0., -20.25, pi),
              (index(24.99,-9.16), 22.93, 0., -10.50, 0.),
              (index(7.18,-45.24), 6.05, 0., -43.16, pi/2.)]
    return [(float(x),0.,float(z),int(q)) for (x,z),q in zip(poses,turn)], lights
