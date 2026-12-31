"""Lesson 16: read a recording, and print where the robot was, once a second.

    ros2 run robot_missions read_bag ~/my_drive
"""
import sys

from rclpy.serialization import deserialize_message
import rosbag2_py
from rosidl_runtime_py.utilities import get_message


def messages(bag, topic):
    """Return all messages of one topic, as a list of (time in seconds, message)."""
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=bag), rosbag2_py.ConverterOptions('', ''))
    types = {t.name: t.type for t in reader.get_all_topics_and_types()}
    if topic not in types:
        sys.exit(f'{topic} is not in this recording. It has: {", ".join(sorted(types))}')
    reader.set_filter(rosbag2_py.StorageFilter(topics=[topic]))
    kind, found = get_message(types[topic]), []
    while reader.has_next():
        _, data, nanoseconds = reader.read_next()
        found.append((nanoseconds / 1e9, deserialize_message(data, kind)))
    return found


def positions(bag):
    """Return the way of the robot, as a list of (time in seconds, x, y). The first time is 0."""
    rows = [(m.header.stamp.sec + m.header.stamp.nanosec / 1e9, m.pose.pose.position.x, m.pose.pose.position.y)
            for _, m in messages(bag, '/odometry/filtered')]
    return [(time - rows[0][0], x, y) for time, x, y in rows]


def main():
    """Print one line for every second of the recording."""
    if len(sys.argv) < 2:
        sys.exit('Which recording? For example: ros2 run robot_missions read_bag ~/my_drive')
    second = 0
    for time, x, y in positions(sys.argv[1]):
        if time >= second:
            print(f'{second:3d} s   x={x:.2f} y={y:.2f}')
            second = second + 1


if __name__ == '__main__':
    main()
