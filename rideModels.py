"""First-person hardware in the same local space as the island's bicycle."""

from math import cos, sin, pi

import numpy as np


def _controls(tube, lathe):
    # The silver bell clamps to the back-swept crossbar. Its narrow base,
    # rolled skirt and button are one continuous turned profile.
    x, y, z = np.eye(3)
    bell = np.array([0., 1.18, -.333])
    steel, enamel, dark = '9ba9b2', 'f7f7ed', '242632'
    lathe(steel, bell, y, [
        (0., .0001), (0., .040), (.005, .044), (.027, .044),
        (.031, .041), (.032, .035), (.041, .035), (.041, .0001)], 56)
    lathe(enamel, bell, y, [
        (.038, .0001), (.038, .052), (.039, .057), (.042, .060),
        (.048, .060), (.050, .059), (.052, .057), (.052, .047),
        (.053, .046), (.077, .046), (.083, .045), (.088, .041),
        (.091, .036), (.092, .031), (.093, .0001)], 64)
    # In the renderer the riding pose maps local -X to screen right.
    tip = np.array([-.177, 1.296, -.333])
    tube(dark, bell + .062*y - .038*x, tip, .0038, .4, 16)
    lathe(dark, tip, y, [(.015*sin(a), .015*cos(a))
                          for a in np.linspace(-pi/2, pi/2, 17)], 32)

    # A turned bezel and a raised, red lowercase i, angled up toward the
    # rider. Both sit on the stem, so steering and looking down reveal the
    # side of the same button that is picked from the default riding pose.
    face = np.array([0., 1.004, -.303])
    normal = .48*y + np.sqrt(1-.48**2)*z
    up = np.cross(normal, x)
    red = 'e21220'
    lathe('f31922', face, normal, [
        (-.111, .0001), (-.111, .043), (-.024, .051), (-.018, .051),
        (-.014, .049), (-.013, .045), (-.013, .0001)], 48)
    lathe(dark, face, normal, [
        (-.016, .0001), (-.016, .044), (-.014, .048), (-.009, .048),
        (-.005, .047), (-.003, .045), (-.003, .0001)], 56)
    lathe(enamel, face, normal, [
        (-.006, .0001), (-.006, .042), (-.004, .044), (-.002, .043),
        (0., .040), (0., .0001)], 56)
    tube(red, face + .021*up - .001*normal, face + .021*up + .002*normal,
         .0086, .1, 36)
    for dx, low, high, width in ((0., -.025, -.017, .016),
                                 (-.001, -.019, .006, .0085),
                                 (.002, -.002, .007, .012)):
        base = face + dx*x
        tube(red, base + low*up, base + high*up, .002, .26, 32, width/.002)


def register():
    # The two rolling wheels (171) and the rounded skateMold board (172)
    # already have attachment tracks. Only the split bicycle needs meshes.
    from cast import matrix, track
    from stunts import bicycle
    bicycle(controls=_controls)
    track('~rideFrame', matrix(), 0, 1, 173)
    track('~rideFork', matrix(), 0, 1, 174)
