import rclpy
from rclpy.node import Node
from robot_basics.nearest_obstacle import nearest_ahead
from sensor_msgs.msg import LaserScan


class FollowMe(Node):

    def __init__(self):
        super().__init__('follow_me')
        self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

    def on_scan(self, scan):
        distance = nearest_ahead(scan.ranges, scan.angle_min, scan.angle_increment)
        self.get_logger().info(f'{distance} m')


def main():
    rclpy.init()
    try:
        rclpy.spin(FollowMe())
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
