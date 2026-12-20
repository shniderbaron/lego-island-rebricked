"""Check the service bay in its original lens using locally imported data."""
from argparse import ArgumentParser
from pathlib import Path
import os
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import garageKit
from roomKit import Kit
import panelKit


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(data):
    os.environ['ISLAND_SOURCE'] = str(data.resolve())
    room = Kit()
    garageKit.build(room)
    panelKit.finish(room, 2)
    for (_, mat), batch in room.batch.items():
        require(np.isfinite(batch).all() and mat % 16 != 2, 'Invalid or flat garage geometry')

    def vertices(color, control, finish=0):
        return np.concatenate(room.batch[color, control * 16 + finish])

    def project(v):
        return v[:, :2] * [680, -680] / v[:, 2:3] + [320, 196]

    # Both the silver casting and red flag must fit inside the metal rim.
    # The highlighted control also owns the glass, leaving the car behind it.
    glass = vertices('82c5ea', 15, 13)
    for color in ('868e95', 'ff1013', 'f5f7fa'):
        v = vertices(color, 15)
        require(np.linalg.norm(project(v) - [556, 78], axis=1).max() < 25.3,
                'Buggy extends past the sign bezel')
        require(v[:, 2].max() < 680 * np.exp(-8.2/680), 'Sign buried in its backing')
    require(project(vertices('ff1013', 15))[:, 1].max() < 68, 'Sign pennant misplaced')
    require(np.ptp(project(vertices('868e95', 15))[:, 0]) > 24, 'Sign wheels too small')

    hood = vertices('ffffff', 0, 14)
    width, height, texture = room.portraitTextures['ffffff', 14]
    require(len(texture) == width * height * 4 and min(width, height) > 0,
            'Missing bonnet print')
    require(np.ptp(hood[:, 6:8], axis=0).min() > .5, 'Bonnet print lost UVs')
    for v in (hood, vertices('ffbc06', 0), vertices('202530', 0)):
        require(v[:, 2].min() > glass[:, 2].max(), 'Car clips through the door')
        require(v[:, 2].max() < 850, 'Car intersects the rear shutter')
    require(set((9, 11, 13, 15, 17)).issubset({mat//16 for _, mat in room.batch}),
            'Missing garage control')
    print('Garage geometry, controls, sign clearance and printed hood passed')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path, help='Imported GameData folder')
    verify(parser.parse_args().data)
