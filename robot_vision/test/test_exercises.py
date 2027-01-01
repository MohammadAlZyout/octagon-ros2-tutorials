"""Automatic checks for the exercises of lessons 20 and 21. You don't need to change this file.

An exercise is skipped until its file exists. Check it with:

    python3 -m pytest -k safety_box         (or low_things)

They need no GPU.
"""
import importlib
from pathlib import Path
import time

import numpy as np
import pytest

FOLDER = Path(__file__).resolve().parent.parent / 'robot_vision'


def get_function(exercise, name):
    """Return your function, or skip the test if the file does not exist yet."""
    if not (FOLDER / f'{exercise}.py').exists():
        pytest.skip(f'{exercise}.py does not exist yet')
    function = getattr(importlib.import_module(f'robot_vision.{exercise}'), name, None)
    assert callable(function), f'{exercise}.py needs a function called {name}. See the lesson.'
    return function


def rows(*points):
    """Turn points (x, y, z) into the three rows of a cloud."""
    return np.array(points, dtype=np.float32).T


@pytest.mark.parametrize('place, points, answer', [
    ('in front', [(2, 0, 0.5)], 1),
    ('behind the robot', [(-2, 0, 0.5)], 0),
    ('too far away', [(4, 0, 0.5)], 0),
    ('at the left side', [(2, 1, 0.5)], 0),
    ('at the right side', [(2, -1, 0.5)], 0),
    ('the floor', [(2, 0, 0.0)], 0),
    ('above the robot', [(2, 0, 2.0)], 0),
    ('two inside, one outside', [(1, 0.4, 0.5), (2, -0.4, 1.0), (5, 0, 0.5)], 2),
])
def test_safety_box_count(place, points, answer):
    """Only the points inside the box count."""
    count, _ = get_function('safety_box', 'safety_box')(rows(*points))
    assert count == answer, f'{place}: {answer} points are in the box, not {count}'


def test_safety_box_nearest():
    """The smallest x in the box. The point behind the robot and the one at the side don't count."""
    cloud = rows((2.5, 0, 0.5), (1.5, 0.2, 0.5), (-1, 0, 0.5), (0.5, 3, 0.5))
    _, nearest = get_function('safety_box', 'safety_box')(cloud)
    assert nearest == pytest.approx(1.5)


def test_safety_box_empty():
    """No point in the box: 0 and None, and no crash."""
    count, nearest = get_function('safety_box', 'safety_box')(rows((9, 9, 9)))
    assert count == 0
    assert nearest is None


def test_safety_box_fast():
    """A million points. A loop over all points is far too slow for that."""
    function = get_function('safety_box', 'safety_box')
    cloud = np.random.default_rng(1).uniform(-20, 20, (3, 1_000_000)).astype(np.float32)
    x, y, z = cloud[:, :10_000]         # a small part first, so that a loop does not need minutes
    start = time.perf_counter()
    for _ in range(3):
        function(np.stack([x, y, z]))
    assert time.perf_counter() - start < 0.03, 'Too slow. Is there a loop over the points?'
    start = time.perf_counter()
    function(cloud)
    assert time.perf_counter() - start < 0.5, 'Too slow. Is there a loop over the points?'


def test_low_things_level():
    """The camera is 0.71 m high and looks 15 degrees down. This point is on the floor."""
    ahead = 0.71 / np.sin(np.radians(15))
    x, y, z = get_function('low_things', 'level')(rows((ahead, 0.5, 0)))[:, 0]
    assert z == pytest.approx(0, abs=0.01), 'this point is on the floor: check the turn, and then the shift up'
    assert x == pytest.approx(2.95, abs=0.01), 'check the turn, and then the shift ahead'
    assert y == pytest.approx(0.5, abs=0.01), 'left and right do not change'


def test_low_things_level_camera():
    """The camera itself: no turn, only the shift."""
    x, y, z = get_function('low_things', 'level')(rows((0, 0, 0)))[:, 0]
    assert (x, y, z) == pytest.approx((0.30, 0, 0.71), abs=0.001)


@pytest.mark.parametrize('place, point', [
    ('the floor', (2, 0, 0.0)),
    ('the lidar sees it', (2, 0, 0.6)),
    ('behind the robot', (-1, 0, 0.2)),
    ('too far away', (4, 0, 0.2)),
    ('at the side', (2, 2, 0.2)),
])
def test_low_things_outside(place, point):
    """Nothing low in front of the robot."""
    answer = get_function('low_things', 'low_things')(rows(*[point] * 30))
    assert answer is None, f'{place}: this does not count'


def test_low_things_nearest():
    """The nearest low point, with its own y."""
    far, near = [(2.5, 1.0, 0.1)] * 30, [(1.5, -0.5, 0.2)] * 30
    floor = [(0.5, 0.0, 0.0)] * 30
    answer = get_function('low_things', 'low_things')(rows(*far, *near, *floor))
    assert answer is not None, 'there are two low things'
    assert tuple(answer) == pytest.approx((1.5, -0.5))


def test_low_things_accident():
    """Three wrong points are not a thing."""
    assert get_function('low_things', 'low_things')(rows(*[(2, 0, 0.2)] * 3)) is None
