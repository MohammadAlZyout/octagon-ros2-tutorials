"""Automatic checks for the lesson "Line by line". You don't need to change this file.

A program is skipped until you write it. Check one with, for example:

    python3 -m pytest -k my_node
"""
import importlib.util
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import pytest

FOLDER = Path(__file__).resolve().parent.parent


def find(name):
    """Return your file, or skip the test if it does not exist yet."""
    file = FOLDER / f'{name}.py'
    if not file.exists():
        pytest.skip(f'{name}.py does not exist yet')
    return file


def load(name):
    """Import your file. It must not start by itself: that is what the last two lines are for."""
    text = find(name).read_text(encoding='utf-8')
    assert '__name__' in text, f"{name}.py needs the last two lines: if __name__ == '__main__': and main()"
    spec = importlib.util.spec_from_file_location(f'line_by_line_{name}', FOLDER / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope='module')
def my_node():
    """Run your node for a few seconds, listen to it, and stop it as Ctrl+C does."""
    file = find('my_node')
    import rclpy
    from std_msgs.msg import Int32
    environment = dict(os.environ, ROS_DOMAIN_ID='83', ROS_AUTOMATIC_DISCOVERY_RANGE='LOCALHOST', PYTHONUNBUFFERED='1')
    context = rclpy.Context()
    os.environ['ROS_AUTOMATIC_DISCOVERY_RANGE'] = 'LOCALHOST'
    rclpy.init(context=context, domain_id=83)
    listener = rclpy.create_node('listener', context=context)
    heard = []
    listener.create_subscription(Int32, '/count', lambda message: heard.append(message.data), 10)
    executor = rclpy.executors.SingleThreadedExecutor(context=context)
    executor.add_node(listener)
    program = subprocess.Popen([sys.executable, str(file)], env=environment, text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    end = time.time() + 15
    while time.time() < end and len(heard) < 3 and program.poll() is None:
        executor.spin_once(timeout_sec=0.1)
        if time.time() > end - 9 and not heard:
            break                                   # it runs, but publishes nothing
    program.send_signal(signal.SIGINT)
    try:
        text = program.communicate(timeout=5)[0]
    except subprocess.TimeoutExpired:
        program.kill()
        text = program.communicate()[0]
    listener.destroy_node()
    rclpy.shutdown(context=context)
    return text, heard


def test_my_node_counts(my_node):
    """It prints Count: 1, Count: 2 and so on."""
    assert 'Count: 1' in my_node[0] and 'Count: 2' in my_node[0], my_node[0][-600:]


def test_my_node_publishes(my_node):
    """The numbers also go to the topic /count, one by one."""
    heard = my_node[1]
    assert len(heard) >= 2, 'Nothing arrived on the topic /count'
    assert heard[1] == heard[0] + 1


def test_my_node_stops(my_node):
    """Ctrl+C stops it without a long error text."""
    assert 'Traceback' not in my_node[0], my_node[0][-600:]


@pytest.mark.parametrize('distance, speed', [
    (1.0, 0.0),         # the right distance: stay
    (1.4, 0.2),         # a little too far: slowly forward
    (0.6, -0.2),        # too close: slowly back
    (9.0, 0.3),         # far away, but never too fast
    (0.1, -0.3),
])
def test_follow_me_speed(distance, speed):
    """The bigger the difference, the faster, up to 0.3 m/s."""
    assert load('follow_me').speed_for(distance) == pytest.approx(speed)


def test_follow_me_nothing():
    """Nothing in front: stand still."""
    assert load('follow_me').speed_for(None) == 0.0
