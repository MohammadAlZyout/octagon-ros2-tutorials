"""Lesson 11: compare three answers to "where is the robot?", and draw them for RViz.

    ros2 run robot_navigation compare_positions
"""
import math

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry, Path
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

# name: the topic with the answer
ANSWERS = {'wheels': '/odom', 'filter': '/odometry/filtered', 'truth': '/truth'}


def distance(a, b):
    """Return the distance in meters between two points (x, y)."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


class ComparePositions(Node):
    """Listens to three positions, prints them once a second, and publishes the way of each one."""

    def __init__(self):
        super().__init__('compare_positions')
        self.now = {}                                   # name: (x, y)
        self.paths = {}
        self.publishers_of = {}
        for name, topic in ANSWERS.items():
            self.paths[name] = Path()
            self.paths[name].header.frame_id = 'odom'
            self.publishers_of[name] = self.create_publisher(Path, f'/path/{name}', 10)
            self.create_subscription(Odometry, topic, lambda message, name=name: self.on_position(name, message), 10)
        self.create_timer(1.0, self.on_timer)

    def on_position(self, name, message):
        """Remember the newest position, and add it to the path after every 2 cm."""
        point = message.pose.pose.position
        path = self.paths[name]
        self.now[name] = (point.x, point.y)
        if path.poses:
            last = path.poses[-1].pose.position
            if distance((last.x, last.y), self.now[name]) < 0.02:
                return
        path.poses.append(PoseStamped(header=path.header, pose=message.pose.pose))
        self.publishers_of[name].publish(path)

    def on_timer(self):
        """Print one line."""
        if len(self.now) < len(ANSWERS):
            missing = [topic for name, topic in ANSWERS.items() if name not in self.now]
            self.get_logger().info(f'Waiting for {", ".join(missing)}')
            return
        text = [f'{name} x={x:.2f} y={y:.2f}' for name, (x, y) in self.now.items()]
        errors = [f'{name} {distance(self.now[name], self.now["truth"]):.2f} m' for name in ('wheels', 'filter')]
        self.get_logger().info(' | '.join(text) + ' | wrong by: ' + ', '.join(errors))


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(ComparePositions())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
