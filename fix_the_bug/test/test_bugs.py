"""Automatic checks for "fix the bug". You don't need to change this file.

A bug is skipped until you change its file. Check one with, for example:

    python3 -m pytest -k bug_5
"""
import hashlib
import importlib
import math
from pathlib import Path
import re

from geometry_msgs.msg import Twist
import numpy as np
import pytest
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter

FOLDER = Path(__file__).resolve().parent.parent
BROKEN = {
    'bug_5': '52cb2f6924193067',
    'bug_6': 'e762d5980506430a',
    'bug_7': 'bc560d56e8691467',
    'bug_8': '38787dd19ead50fe',
    'bug_9': 'c19f40c905af3bd5',
    'bug_10': '3a6a7b0227093865',
    'bug_11': '24d1c1d08a45c75a',
    'bug_12': '01119f4e41f31827',
    'bug_13': '396ea1bb77fa1ac8',
    'bug_14': '49604f70b7822d9b',
    'bug_15': 'f6e6afd83ddcf2b8',
    'bug_16': '888348416306b51b',
    'bug_17': '259be9fbd3669ff3',
    'bug_18': '4ea13902045b403f',
    'bug_19': '2990590b208f3b68',
    'bug_20': 'e08981e89453e7bb',
    'bug_21': 'd1fc1fe934ea3362',
    'bug_22': '861980efce008e7a',
}


def load(name):
    """Import a program, or skip the test while it is still the broken original."""
    file = FOLDER / 'fix_the_bug' / f'{name}.py'
    if hashlib.sha256(file.read_bytes().replace(b'\r\n', b'\n')).hexdigest()[:16] == BROKEN[name]:
        pytest.skip(f'{name}.py is not changed yet')
    return importlib.import_module(f'fix_the_bug.{name}')


@pytest.fixture
def start():
    """Start ROS and the node of a program, and stop them afterwards."""
    rclpy.init()

    def make(module):
        classes = [c for c in vars(module).values() if isinstance(c, type) and issubclass(c, Node) and c is not Node]
        assert len(classes) == 1, 'the file needs exactly one node class'
        return classes[0]()
    yield make
    rclpy.shutdown()


def test_bug_4():
    """The command must be in setup.py."""
    lines = [line.split('#')[0] for line in (FOLDER / 'setup.py').read_text().splitlines()]
    if not any('bug_4' in line for line in lines):
        pytest.skip('bug_4 is not fixed yet')
    commands = re.findall(r"""['"]\s*(\w+)\s*=\s*([\w.]+):(\w+)\s*['"]\s*,""", '\n'.join(lines))
    assert ('bug_4', 'fix_the_bug.bug_4', 'main') in commands, 'compare your line with the one of bug_5, also the comma'
    assert len(commands) >= 7, 'one of the other commands is missing now. Is there a comma after each line?'


def test_bug_5(start):
    """The node must listen to the topic that turtlesim uses."""
    node = start(load('bug_5'))
    assert '/turtle1/pose' in {s.topic_name for s in node.subscriptions}, 'still the wrong topic'


def test_bug_6(start):
    """The speed must accept 1.5."""
    node = start(load('bug_6'))
    result = node.set_parameters([Parameter('speed', value=1.5)])[0]
    assert result.successful, result.reason
    assert node.get_parameter('speed').value == 1.5


def test_bug_7(start):
    """The commands must come faster than the watchdog's half second."""
    node = start(load('bug_7'))
    assert '/cmd_vel' in {p.topic_name for p in node.publishers if p.msg_type is Twist}
    periods = [timer.timer_period_ns / 1e9 for timer in node.timers]
    assert periods and min(periods) <= 0.25, 'the commands still come too slowly'


def test_bug_8():
    """A wall at the side must not count."""
    nearest_ahead = load('bug_8').nearest_ahead
    ranges = [1.0] * 541
    for i in range(240, 301):               # 15 degrees to each side
        ranges[i] = 5.0
    step = math.radians(0.5)
    assert nearest_ahead(ranges, -270 * step, step) == 5.0, 'the wall at the side still counts'
    ranges[270 + 16] = 2.0                  # 8 degrees to the left
    assert nearest_ahead(ranges, -270 * step, step) == 2.0, 'something 8 degrees to the side must count'


def test_bug_9():
    """The first number is the row."""
    pixel_at = load('bug_9').pixel_at
    table = np.zeros((240, 424, 3), np.uint8)
    table[10, 414] = [1, 2, 3]
    assert list(pixel_at(table, 414, 10)) == [1, 2, 3]


def test_bug_10():
    """The lidar sits in front, so the obstacle is farther from base_link."""
    x, y = load('bug_10').in_base_link(2.0, math.pi / 2)
    assert (x, y) == pytest.approx((0.30, 2.0))
    assert load('bug_10').in_base_link(3.4, 0.0) == pytest.approx((3.7, 0.0))


def test_bug_11():
    """Turning speed times time is an angle."""
    add_turn = load('bug_11').add_turn
    assert add_turn(1.0, 0.5, 0.02) == pytest.approx(1.01)
    assert add_turn(0.0, -2.0, 0.5) == pytest.approx(-1.0)


def test_bug_12():
    """The corner of the map is not at (0, 0)."""
    assert load('bug_12').cell_of(0.02, 0.02, -2.0, -2.5, 0.05) == (40, 50)


def test_bug_13():
    """A place on the map must be measured on the map."""
    goal = load('bug_13').make_goal(2.0, 0.5)
    assert goal.header.frame_id == 'map'
    assert (goal.pose.position.x, goal.pose.position.y) == (2.0, 0.5)


def test_bug_14():
    """There and back is a way of 2 m."""
    rows = [(0, 0.0, 0.0), (1, 0.5, 0.0), (2, 1.0, 0.0), (3, 0.5, 0.0), (4, 0.0, 0.0)]
    assert load('bug_14').distance_driven(rows) == pytest.approx(2.0)


def test_bug_15():
    """The place must be on the side of the robot."""
    stop_before = load('bug_15').stop_before
    assert stop_before(0.0, 0.0, 3.0, 0.0, 1.0) == pytest.approx((2.0, 0.0))
    assert stop_before(1.0, 1.0, 1.0, 4.0, 1.0) == pytest.approx((1.0, 3.0))


def test_bug_16():
    """After a turn, the way must be clearly free, not only a little."""
    next_state = load('bug_16').next_state
    assert next_state('DRIVE', 0.7) == 'TURN'
    assert next_state('TURN', 0.9) == 'TURN', 'at 0.9 m, it drives again, and a moment later it has to turn again'
    assert next_state('TURN', 3.0) == 'DRIVE'


def test_bug_17():
    """Never more than half a circle."""
    turn_needed = load('bug_17').turn_needed
    assert turn_needed(170, -170) == pytest.approx(-20)
    assert turn_needed(-170, 170) == pytest.approx(20)
    assert turn_needed(90, 0) == pytest.approx(90)


def test_bug_18():
    """Less time means faster: more than 1."""
    times_faster = load('bug_18').times_faster
    assert times_faster(10.0, 2.0) == pytest.approx(5)
    assert times_faster(1.0, 4.0) == pytest.approx(0.25)


def test_bug_19():
    """Row 0 is at the top. So a pixel in a high row is below the camera."""
    height_of = load('bug_19').height_of
    assert height_of(233.5, 2.0) == pytest.approx(-1)
    assert height_of(6.5, 2.0) == pytest.approx(1)
    assert height_of(120, 5.0) == pytest.approx(0)


def test_bug_20():
    """All lengths in meters."""
    distance = load('bug_20').distance
    assert distance(10) == pytest.approx(2.724)
    assert distance(20) == pytest.approx(1.362)


def test_bug_21():
    """A small difference is good. And the best partner must be much better than the second best."""
    is_sure = load('bug_21').is_sure
    assert is_sure(40, 210)
    assert not is_sure(180, 185)


@pytest.mark.parametrize('price', [0.5, 5.0])
def test_bug_22(price):
    """Too low must go up, too high must go down. After some receipts, one pen costs 2 dollars."""
    learn = load('bug_22').learn
    assert abs(learn(price, 1, 2) - 2) < abs(price - 2), 'after one receipt, the price must be nearer to 2'
    for _ in range(20):
        for receipt in ((1, 2), (3, 6), (2, 4)):
            price = learn(price, *receipt)
    assert price == pytest.approx(2, abs=0.01)
