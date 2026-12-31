"""Bug 11: turn the robot once around. It should say about 360 degrees, but it says many thousands.

    ros2 run fix_the_bug bug_11
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Imu


def add_turn(heading, speed, seconds):
    """Return the new heading. The robot turned with this speed (radians per second) for so many seconds."""
    return heading + speed


class Heading(Node):
    """Listens to the IMU, and adds up all turns."""

    def __init__(self):
        super().__init__('bug_11')
        self.heading = 0.0
        self.last = None            # the time of the message before
        self.create_subscription(Imu, '/imu', self.on_imu, 10)
        self.create_timer(1.0, self.on_timer)

    def on_imu(self, message):
        """Run 50 times a second."""
        now = message.header.stamp.sec + message.header.stamp.nanosec / 1e9
        if self.last is not None:
            self.heading = add_turn(self.heading, message.angular_velocity.z, now - self.last)
        self.last = now

    def on_timer(self):
        """Run once a second."""
        self.get_logger().info(f'Turned {math.degrees(self.heading):.0f} degrees')


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(Heading())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
