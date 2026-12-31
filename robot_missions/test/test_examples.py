"""Checks that the finished examples of lessons 16 to 19 work."""
import math

from geometry_msgs.msg import Transform
import pytest
from robot_missions.battery import next_charge
from robot_missions.camera_to_map import FOCAL, move_point, pixel_to_point
from robot_missions.wanderer import next_state


def test_pixel_to_point():
    """The middle is straight ahead, and the edge is 43 degrees to the side."""
    assert pixel_to_point(120, 212, 2.0) == pytest.approx((2.0, 0.0, 0.0))
    x, y, _ = pixel_to_point(120, 0, 2.0)
    assert math.degrees(math.atan2(y, x)) == pytest.approx(43.0)
    assert pixel_to_point(120 - FOCAL, 212, 1.0)[2] == pytest.approx(1.0)


def test_move_point():
    """Turn 90 degrees to the left, and shift."""
    move = Transform()
    move.translation.x = 1.0
    move.rotation.z = move.rotation.w = math.sqrt(0.5)
    assert move_point((2.0, 0.0, 0.5), move) == pytest.approx((1.0, 2.0, 0.5))


def test_wanderer():
    """Between 0.8 and 1.5 m, every state stays as it is."""
    assert next_state('DRIVE', 0.5) == 'TURN'
    assert next_state('TURN', 1.0) == 'TURN'
    assert next_state('TURN', 2.0) == 'DRIVE'
    assert next_state('DRIVE', 1.0) == 'DRIVE'


def test_battery():
    """It stays between 0 and 100."""
    assert next_charge(100.0, True) == 100.0
    assert next_charge(0.0, False) == 0.0
    assert next_charge(50.0, True) > 50.0 > next_charge(50.0, False)
