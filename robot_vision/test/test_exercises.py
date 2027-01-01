"""Automatic checks for the exercise of lesson 20. You don't need to change this file.

An exercise is skipped until its file exists. Check it with:

    python3 -m pytest -k safety_box

It needs no GPU.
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
