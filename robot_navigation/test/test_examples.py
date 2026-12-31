"""Checks that the finished examples and the map work."""
import math
from pathlib import Path

import pytest
from robot_navigation.compare_positions import distance


def test_distance():
    """Pythagoras: 3, 4 and 5."""
    assert distance((1, 1), (4, 5)) == pytest.approx(5.0)


def test_make_goal():
    """A quaternion uses half of the angle."""
    pytest.importorskip('nav2_msgs')
    from robot_navigation.go_to import make_goal
    goal = make_goal(4.0, 3.0, 90.0)
    assert goal.header.frame_id == 'map'
    assert goal.pose.orientation.z == pytest.approx(math.sqrt(0.5))
    assert goal.pose.orientation.w == pytest.approx(math.sqrt(0.5))


def test_map_belongs_to_its_text_file():
    """The text file names the picture next to it."""
    maps = Path(__file__).resolve().parent.parent / 'maps'
    line = (maps / 'house.yaml').read_text().splitlines()[0]
    assert (maps / line.split()[1]).read_bytes().startswith(b'P5')
