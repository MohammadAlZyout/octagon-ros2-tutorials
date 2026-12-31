"""Lesson 18: a robot with two states. It drives until something is near, and then it turns until the way is free.

    ros2 run robot_missions wanderer
"""
import math

from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


def next_state(state, free):
    """Return the next state. free is the distance ahead, in meters."""
    if state == 'DRIVE' and free < 0.8:
        return 'TURN'
    if state == 'TURN' and free > 1.5:
        return 'DRIVE'
    return state


class Wanderer(Node):
    """Looks at the lidar, decides, and drives."""

    def __init__(self):
        super().__init__('wanderer')
        self.state = 'DRIVE'
        self.free = 0.0
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)
        self.create_timer(0.1, self.on_timer)

    def on_scan(self, scan):
        """Remember the nearest thing ahead, 35 degrees to both sides."""
        ahead = [d for i, d in enumerate(scan.ranges)
                 if abs(scan.angle_min + i * scan.angle_increment) < math.radians(35) and d > scan.range_min]
        self.free = min(ahead)

    def on_timer(self):
        """Run ten times a second: decide first, and then act."""
        new = next_state(self.state, self.free)
        if new != self.state:
            self.get_logger().info(f'{self.state} -> {new}')
            self.state = new
        command = Twist()
        if self.state == 'DRIVE':
            command.linear.x = 0.3
        else:
            command.angular.z = 0.6
        self.publisher.publish(command)


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(Wanderer())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
