"""Automatic checks for the exercises of lessons 14 to 17. You don't need to change this file.

An exercise is skipped until its file exists. Check one exercise with, for example:

    python3 -m pytest -k trip_report

They need no simulation: we make up messages, and check your answers.
"""
import importlib
import inspect
import math
from pathlib import Path
import time

from geometry_msgs.msg import Twist
import numpy as np
import pytest
import rclpy
from rclpy.action import ActionServer
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from sensor_msgs.msg import BatteryState, NavSatFix

FOLDER = Path(__file__).resolve().parent.parent / 'robot_missions'


def load(exercise):
    """Import your file, or skip the test if it does not exist yet."""
    if not (FOLDER / f'{exercise}.py').exists():
        pytest.skip(f'{exercise}.py does not exist yet')
    try:
        return importlib.import_module(f'robot_missions.{exercise}')
    except ModuleNotFoundError as error:
        if error.name and error.name.startswith('nav2_msgs'):
            pytest.skip('Nav2 is not installed here')
        raise


def get_function(exercise, name):
    """Return your function."""
    function = getattr(load(exercise), name, None)
    assert callable(function), f'{exercise}.py needs a function called {name}. See the lesson.'
    return function


@pytest.fixture
def ros():
    """Start ROS before a test, and stop it afterwards."""
    rclpy.init()
    yield
    rclpy.shutdown()


def node_class(exercise):
    """Return the node class in your file."""
    module = load(exercise)
    classes = [c for _, c in inspect.getmembers(module, inspect.isclass)
               if issubclass(c, Node) and c.__module__ == module.__name__]
    assert len(classes) == 1, f'{exercise}.py needs one node class, like the example'
    assert callable(getattr(module, 'main', None)), f'{exercise}.py needs a main function'
    return classes[0]


# ----- Lesson 14: trip_report -----

THERE_AND_BACK = [(0.0, 0.0, 0.0), (1.0, 0.3, 0.4), (2.0, 0.6, 0.8), (4.0, 0.0, 0.0)]


def test_trip_report_distance():
    """There and back is a way of 2 m, and not 0 m."""
    assert get_function('trip_report', 'distance_driven')(THERE_AND_BACK) == pytest.approx(2.0), 'add all small steps'


def test_trip_report_average():
    """Speed is distance divided by time."""
    assert get_function('trip_report', 'average_speed')(THERE_AND_BACK) == pytest.approx(0.5)


def test_trip_report_top_speed():
    """The fastest part, not the average."""
    rows = [(i * 0.1, 0.02 * i, 0.0) for i in range(51)]                # 0.2 m/s for 5 s
    rows += [(5 + i * 0.1, 1.0 + 0.04 * i, 0.0) for i in range(1, 51)]  # then 0.4 m/s for 5 s
    assert get_function('trip_report', 'top_speed')(rows) == pytest.approx(0.4, abs=0.02)


def test_trip_report_one_message():
    """A recording with only one message must not crash."""
    assert get_function('trip_report', 'average_speed')([(0.0, 1.0, 1.0)]) == 0.0, 'you cannot divide by 0 seconds'


# ----- Lesson 15: go_to_orange -----

def picture(rows, columns):
    """Return a gray picture with an orange rectangle in it."""
    table = np.full((240, 424, 3), 120, np.uint8)
    table[rows, columns] = [230, 95, 10]
    return table


def test_go_to_orange_middle():
    """Row first, then column."""
    orange_middle = get_function('go_to_orange', 'orange_middle')
    row, column = orange_middle(picture(slice(100, 141), slice(300, 321)))
    assert (row, column) == pytest.approx((120, 310), abs=1)
    assert orange_middle(picture(slice(0, 0), slice(0, 0))) is None, 'without orange, return None'


@pytest.mark.parametrize('robot, box, place, degrees', [
    ((0.0, 0.0), (3.0, 0.0), (2.0, 0.0), 0.0),
    ((1.0, 1.0), (1.0, 4.0), (1.0, 3.0), 90.0),
    ((4.0, 0.0), (1.0, 0.0), (2.0, 0.0), 180.0)])
def test_go_to_orange_stop(robot, box, place, degrees):
    """Stop 1 m before the box, and look at it."""
    x, y, angle = get_function('go_to_orange', 'stop_before')(*robot, *box, 1.0)
    assert (x, y) == pytest.approx(place, abs=1e-6), 'the goal must be before the box, on the side of the robot'
    assert math.cos(math.radians(angle - degrees)) == pytest.approx(1.0), 'at the end, look at the box'


def test_go_to_orange_node(ros):
    """The node needs both images."""
    pytest.importorskip('nav2_msgs.action')
    topics = {s.topic_name for s in node_class('go_to_orange')().subscriptions}
    assert {'/camera/image', '/camera/depth_image'} <= topics, 'listen to the colors and to the distances'


# ----- Lesson 16: night_guard -----

@pytest.mark.parametrize('state, battery, at_home, answer', [
    ('PATROL', 0.8, False, 'PATROL'), ('PATROL', 0.1, False, 'GO_HOME'),
    ('GO_HOME', 0.1, False, 'GO_HOME'), ('GO_HOME', 0.1, True, 'CHARGE'),
    ('CHARGE', 0.5, True, 'CHARGE'), ('CHARGE', 1.0, True, 'PATROL')])
def test_night_guard_states(state, battery, at_home, answer):
    """Every state knows when it ends."""
    assert get_function('night_guard', 'next_state')(state, battery, at_home) == answer


def test_night_guard_goes_home(ros):
    """A pretended Nav2 and an empty battery: after the first place, the robot must go home."""
    messages = pytest.importorskip('nav2_msgs.action')
    goals = []

    def drive(handle):
        time.sleep(0.05)
        goals.append((handle.request.pose.pose.position.x, handle.request.pose.pose.position.y))
        handle.succeed()
        return messages.NavigateToPose.Result()

    pretended = rclpy.create_node('pretended_robot')
    server = ActionServer(pretended, messages.NavigateToPose, '/navigate_to_pose', drive)
    battery = pretended.create_publisher(BatteryState, '/battery', 10)
    pretended.create_timer(0.02, lambda: battery.publish(BatteryState(percentage=0.1)))
    runner = SingleThreadedExecutor()
    runner.add_node(pretended)
    runner.spin_once(timeout_sec=0.1)
    runner.add_node(node_class('night_guard')())
    end = time.time() + 8
    while (0.0, 0.0) not in goals and time.time() < end:
        runner.spin_once(timeout_sec=0.1)
    waited = len(goals)
    end = time.time() + 2
    while time.time() < end:
        runner.spin_once(timeout_sec=0.1)
    server.destroy()
    assert (0.0, 0.0) in goals, f'the battery is at 10 %, but the robot does not go home. It went to {goals}'
    assert len(goals) == waited, 'the battery is still empty. Stay at home until it is full'


# ----- Lesson 17: gps_drive -----

def test_gps_drive_meters():
    """From degrees to meters."""
    to_meters = get_function('gps_drive', 'to_meters')
    assert to_meters(51.001, 7.0, 51.0, 7.0) == pytest.approx((0.0, 111.3), abs=0.3), 'latitude is north'
    assert to_meters(0.0, 0.001, 0.0, 0.0) == pytest.approx((111.3, 0.0), abs=0.3), 'longitude is east'
    assert to_meters(60.0, 0.001, 60.0, 0.0) == pytest.approx((55.7, 0.0), abs=0.3), \
        'far from the equator, a degree of longitude is shorter: use the cosine'


@pytest.mark.parametrize('target, heading, answer', [(90, 0, 90), (0, 90, -90), (170, -170, -20), (-170, 170, 20)])
def test_gps_drive_turn(target, heading, answer):
    """Always the short way around. All numbers are in degrees here."""
    turn = get_function('gps_drive', 'turn_needed')(math.radians(target), math.radians(heading))
    assert math.degrees(turn) == pytest.approx(answer), f'from {heading} to {target} degrees, turn by {answer}'


def test_gps_drive_node(ros):
    """The node listens to the GPS, and sends speeds."""
    node = node_class('gps_drive')()
    assert NavSatFix in {s.msg_type for s in node.subscriptions if s.topic_name == '/gps'}
    assert Twist in {p.msg_type for p in node.publishers if p.topic_name == '/cmd_vel'}
