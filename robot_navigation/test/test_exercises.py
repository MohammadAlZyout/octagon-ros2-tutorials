"""Automatic checks for the exercises of lessons 12, 13 and 15. You don't need to change this file.

An exercise is skipped until its file exists. Check one exercise with, for example:

    python3 -m pytest -k my_odometry

They need no simulation: we make up messages, and check your answers.
"""
import importlib
import inspect
import math
from pathlib import Path
import time

from nav_msgs.msg import OccupancyGrid
import pytest
import rclpy
from rclpy.action import ActionServer
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy
from sensor_msgs.msg import Imu, JointState

FOLDER = Path(__file__).resolve().parent.parent / 'robot_navigation'
RADIUS = 0.045
WHEEL_DISTANCE = 0.48


def load(exercise):
    """Import your file, or skip the test if it does not exist yet."""
    if not (FOLDER / f'{exercise}.py').exists():
        pytest.skip(f'{exercise}.py does not exist yet')
    try:
        return importlib.import_module(f'robot_navigation.{exercise}')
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


# ----- Lesson 12: my_odometry -----

def test_my_odometry_straight():
    """Both wheels turn once: the robot drives one circumference."""
    distance, turn = get_function('my_odometry', 'wheel_step')(2 * math.pi, 2 * math.pi)
    assert distance == pytest.approx(2 * math.pi * RADIUS), 'one turn of a wheel is 2 * pi * radius'
    assert turn == pytest.approx(0.0), 'both wheels did the same, so the robot does not turn'


def test_my_odometry_turn():
    """The right wheel forward and the left one back: turn left on the spot."""
    distance, turn = get_function('my_odometry', 'wheel_step')(-1.0, 1.0)
    assert distance == pytest.approx(0.0), 'the middle of the robot does not move'
    assert turn == pytest.approx(2 * RADIUS / WHEEL_DISTANCE), 'turn = (right - left) / distance between the wheels'


def test_my_odometry_direction():
    """Driving goes where the robot looks."""
    next_position = get_function('my_odometry', 'next_position')
    assert next_position(1.0, 2.0, 0.0, 0.5, 0.0) == pytest.approx((1.5, 2.0, 0.0))
    assert next_position(1.0, 2.0, math.pi / 2, 0.5, 0.0) == pytest.approx((1.0, 2.5, math.pi / 2))
    assert next_position(1.0, 2.0, 0.3, 0.0, 0.2) == pytest.approx((1.0, 2.0, 0.5)), 'add the turn to the heading'


def test_my_odometry_circle():
    """Many small steps around a circle end at the start."""
    next_position = get_function('my_odometry', 'next_position')
    x = y = heading = 0.0
    for _ in range(3600):
        x, y, heading = next_position(x, y, heading, 0.001, math.radians(0.1))
    assert (x, y) == pytest.approx((0.0, 0.0), abs=0.01)


def test_my_odometry_node(ros):
    """The node listens to the wheels, or to the wheels and the IMU."""
    node = node_class('my_odometry')()
    kinds = {s.topic_name: s.msg_type for s in node.subscriptions}
    assert kinds.get('/joint_states') is JointState, 'the node must listen to /joint_states (JointState)'
    if '/imu' in kinds:
        assert kinds['/imu'] is Imu


# ----- Lesson 13: map_reader -----

def small_map():
    """Return a map of 4 x 3 cells: a wall below, free above, and one unknown cell."""
    grid = OccupancyGrid()
    grid.info.resolution = 0.5
    grid.info.width, grid.info.height = 4, 3
    grid.info.origin.position.x, grid.info.origin.position.y = -1.0, -0.5
    grid.data = [100, 100, 100, 100,
                 0, 0, 0, 100,
                 0, 0, 0, -1]
    return grid


def test_map_reader_cell():
    """From meters to column and row."""
    cell_of = get_function('map_reader', 'cell_of')
    assert tuple(cell_of(0.1, 0.1, -1.0, -0.5, 0.5)) == (2, 1), 'first subtract the origin, then divide'
    assert tuple(cell_of(-1.99, -2.49, -2.0, -2.5, 0.05)) == (0, 0)


@pytest.mark.parametrize('x, y, answer', [
    (0.1, 0.1, 'free'), (0.1, -0.4, 'wall'), (0.9, 0.1, 'wall'), (0.9, 0.9, 'unknown')])
def test_map_reader_meaning(x, y, answer):
    """What is at this place?"""
    assert get_function('map_reader', 'what_is_at')(small_map(), x, y) == answer


@pytest.mark.parametrize('x, y', [(5.0, 0.1), (0.1, 5.0), (-1.2, 0.1), (0.1, -0.7)])
def test_map_reader_outside(x, y):
    """Outside of the map, nothing is known."""
    assert get_function('map_reader', 'what_is_at')(small_map(), x, y) == 'unknown', 'this place is outside of the map'


def test_map_reader_node(ros):
    """The node must also get a map that was sent before it started."""
    node = node_class('map_reader')()
    found = [s for s in node.subscriptions if s.topic_name == '/map']
    assert found, 'the node must listen to /map'
    assert found[0].msg_type is OccupancyGrid
    assert found[0].qos_profile.durability == DurabilityPolicy.TRANSIENT_LOCAL, 'use the QoS from the lesson'


# ----- Lesson 15: patrol -----

def test_patrol_places():
    """At least three places, all inside the house."""
    places = getattr(load('patrol'), 'PLACES', None)
    assert places and len(places) >= 3, 'make a list PLACES with at least three places'
    for x, y, _ in places:
        assert -2 < x < 8 and -2.5 < y < 5.5, f'({x}, {y}) is outside of the house'


def test_patrol_drives_everywhere(ros):
    """A pretended Nav2 takes your goals. They must come one after the other, in your order."""
    messages = pytest.importorskip('nav2_msgs.action')
    module = load('patrol')
    goals, busy = [], []

    def drive(handle):
        assert not busy, 'wait for the result before you send the next goal'
        busy.append(1)
        time.sleep(0.05)
        goals.append(handle.request.pose)
        busy.clear()
        handle.succeed()
        return messages.NavigateToPose.Result()

    pretended = rclpy.create_node('pretended_nav2')
    server = ActionServer(pretended, messages.NavigateToPose, '/navigate_to_pose', drive)
    runner = SingleThreadedExecutor()
    runner.add_node(pretended)
    runner.spin_once(timeout_sec=0.1)
    runner.add_node(node_class('patrol')())
    end = time.time() + 10
    while len(goals) < len(module.PLACES) and time.time() < end:
        runner.spin_once(timeout_sec=0.1)
    server.destroy()
    assert len(goals) >= len(module.PLACES), f'only {len(goals)} of {len(module.PLACES)} goals came'
    for goal, (x, y, _) in zip(goals, module.PLACES):
        assert goal.header.frame_id == 'map'
        assert (goal.pose.position.x, goal.pose.position.y) == pytest.approx((x, y))
