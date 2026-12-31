import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from robot_basics.nearest_obstacle import nearest_ahead
from sensor_msgs.msg import LaserScan


def speed_for(distance):
    if distance is None:
        return 0.0
    speed = 0.5 * (distance - 1.0)
    return max(-0.3, min(0.3, speed))


class FollowMe(Node):

    def __init__(self):
        super().__init__('follow_me')
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

    def on_scan(self, scan):
        distance = nearest_ahead(scan.ranges, scan.angle_min, scan.angle_increment)
        command = Twist()
        command.linear.x = speed_for(distance)
        self.publisher.publish(command)


def main():
    rclpy.init()
    try:
        rclpy.spin(FollowMe())
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
