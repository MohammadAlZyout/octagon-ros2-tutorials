"""Automatic checks for the exercises of lessons 20 to 24. You don't need to change this file.

An exercise is skipped until its file exists. Check it with:

    python3 -m pytest -k safety_box         (or low_things, find_jump, two_rays, ray_color)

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


def two_pictures(jump):
    """Make a left picture with a pattern, and a right one where everything is farther to the left."""
    left = np.random.default_rng(7).integers(0, 256, (60, 120)).astype(np.float32)
    return left, np.roll(left, -jump, axis=1)


def test_find_jump_distance():
    """Focal length 227 pixels, and 0.12 m between the eyes."""
    distance = get_function('find_jump', 'distance')
    assert distance(10) == pytest.approx(2.724, abs=0.001), 'focal length * distance of the eyes / jump, in meters'
    assert distance(20) == pytest.approx(1.362, abs=0.001), 'twice the jump is half the distance'


@pytest.mark.parametrize('jump', [1, 3, 12, 30])
def test_find_jump_found(jump):
    """The piece of the left picture is somewhere in the right picture."""
    left, right = two_pictures(jump)
    assert get_function('find_jump', 'find_jump')(left, right, 30, 60) == jump


def test_find_jump_noise():
    """Two real cameras never see exactly the same color."""
    left, right = two_pictures(9)
    right = right + np.random.default_rng(3).normal(5, 4, right.shape)
    found = get_function('find_jump', 'find_jump')(left, right, 30, 60)
    assert found == 9, 'the best piece is the one with the smallest difference. It is never exactly 0'


def test_find_jump_plain():
    """A plain wall: every piece looks the same, so there is no answer."""
    plain = np.full((60, 120), 128, dtype=np.float32)
    assert get_function('find_jump', 'find_jump')(plain, plain, 30, 60) is None


def test_find_jump_edge():
    """Near the left edge, only a few jumps fit into the right picture."""
    left, right = two_pictures(2)
    found = get_function('find_jump', 'find_jump')(left, right, 30, 10)
    assert found == 2, 'never look outside of the right picture: a negative column counts from the other end'


def two_rays(place1, ray1, place2, ray2):
    """Ask your function."""
    return get_function('two_rays', 'meet')(*(np.array(v, dtype=float) for v in (place1, ray1, place2, ray2)))


def test_two_rays_flat():
    """The example of the lesson: both rays are 1 m above the floor."""
    answer = two_rays((0, 0, 1), (1, 1, 0), (2, 0, 1), (-1, 1, 0))
    assert answer is not None, 'these two rays meet'
    point, gap = answer
    assert point == pytest.approx((1, 1, 1), abs=0.001)
    assert gap == pytest.approx(0, abs=0.001)


@pytest.mark.parametrize('point', [(0.5, 2, 0.3), (-1, 1, 1.2), (3, 4, 0)])
def test_two_rays_space(point):
    """Any place in the room. A ray may have any length: only its direction counts."""
    place1, place2 = np.array((0, 0, 0.85)), np.array((1, -0.2, 0.85))
    answer = two_rays(place1, 0.1 * (point - place1), place2, 7 * (point - place2))
    assert answer is not None, 'these two rays meet'
    assert answer[0] == pytest.approx(point, abs=0.001)


def test_two_rays_gap():
    """One ray goes 10 cm above the other one. The point is in the middle."""
    answer = two_rays((0, 0, 1), (1, 1, 0), (2, 0, 1.1), (-1, 1, 0))
    assert answer is not None, 'real rays never meet exactly, so a small gap is no mistake'
    point, gap = answer
    assert point == pytest.approx((1, 1, 1.05), abs=0.001)
    assert gap == pytest.approx(0.1, abs=0.001)


@pytest.mark.parametrize('degrees', [0, 0.3])
def test_two_rays_parallel(degrees):
    """Both cameras look in almost the same direction: a tiny mistake moves the point by many meters."""
    angle = np.radians(90 + degrees)
    assert two_rays((0, 0, 1), (0, 1, 0), (1, 0, 1), (np.cos(angle), np.sin(angle), 0)) is None


def test_two_rays_small_angle():
    """5 degrees are enough."""
    angle = np.radians(95)
    assert two_rays((0, 0, 1), (0, 1, 0), (1, 0, 1), (np.cos(angle), np.sin(angle), 0)) is not None


def test_two_rays_behind():
    """These lines meet behind the cameras. No camera sees behind itself."""
    assert two_rays((0, 0, 1), (-1, -1, 0), (2, 0, 1), (1, -1, 0)) is None


RED, GREEN, BLUE = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def ray_color(density, colors, length=0.1):
    """Ask your function."""
    answer = get_function('ray_color', 'ray_color')(np.array(density, dtype=float), np.array(colors, dtype=float), length)
    assert answer is not None and len(answer) == 2, 'return two things: the color, and the light that is left'
    return answer


def test_ray_color_air():
    """Only air: nothing to see, and all the light is left."""
    color, left = ray_color([0, 0, 0], [RED, GREEN, BLUE])
    assert color == pytest.approx((0, 0, 0))
    assert left == pytest.approx(1)


@pytest.mark.parametrize('place', [0, 1, 2])
def test_ray_color_wall(place):
    """Air, and one thick wall. We see the color of the wall."""
    density = [0, 0, 0]
    density[place] = 500
    color, left = ray_color(density, [RED, GREEN, BLUE])
    assert color == pytest.approx((RED, GREEN, BLUE)[place], abs=0.001)
    assert left == pytest.approx(0, abs=0.001)


def test_ray_color_behind():
    """Two walls: the first one hides the second one."""
    color, _ = ray_color([0, 500, 500], [RED, GREEN, BLUE])
    assert color == pytest.approx(GREEN, abs=0.001), 'the first wall must hide the second one'


def test_ray_color_fog():
    """The example of the lesson: every piece takes half of the light that is still there."""
    half = np.log(2) / 0.1
    color, left = ray_color([half, half], [RED, GREEN])
    assert color == pytest.approx((0.5, 0.25, 0), abs=0.001)
    assert left == pytest.approx(0.25, abs=0.001)


def test_ray_color_length():
    """One long piece is the same as two short pieces."""
    long, left_long = ray_color([3], [BLUE], 0.4)
    short, left_short = ray_color([3, 3], [BLUE, BLUE], 0.2)
    assert long == pytest.approx((0, 0, 1 - np.exp(-1.2)), abs=0.001)
    assert long == pytest.approx(short, abs=0.001)
    assert left_long == pytest.approx(left_short, abs=0.001)


def test_ray_color_nothing_lost():
    """In a white world, all shares together and the rest of the light are 1."""
    density = np.random.default_rng(4).uniform(0, 8, 30)
    color, left = ray_color(density, np.ones((30, 3)))
    assert color + left == pytest.approx((1, 1, 1), abs=0.001)
