"""Lesson 15: where on the map is the thing in the middle of the camera image?

    ros2 run robot_missions camera_to_map
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from robot_basics.image_center import depth_table
from sensor_msgs.msg import Image
from tf2_ros import Buffer, TransformException, TransformListener

WIDTH, HEIGHT = 424, 240                                # the size of the image, in pixels
FOCAL = (WIDTH / 2) / math.tan(math.radians(86) / 2)    # the camera sees 86 degrees


def pixel_to_point(row, column, depth):
    """Return x (ahead), y (left) and z (up) in meters, measured from the camera."""
    left = WIDTH / 2 - column                           # so many pixels left of the middle
    up = HEIGHT / 2 - row                               # so many pixels above the middle
    return depth, depth * left / FOCAL, depth * up / FOCAL


def move_point(point, transform):
    """Return the point, measured from another frame: first turn it, then shift it."""
    x, y, z = point
    q, t = transform.rotation, transform.translation
    # Turn it. This is the rotation matrix of lesson 10, for all three directions
    turned_x = (1 - 2 * (q.y**2 + q.z**2)) * x + 2 * (q.x * q.y - q.z * q.w) * y + 2 * (q.x * q.z + q.y * q.w) * z
    turned_y = 2 * (q.x * q.y + q.z * q.w) * x + (1 - 2 * (q.x**2 + q.z**2)) * y + 2 * (q.y * q.z - q.x * q.w) * z
    turned_z = 2 * (q.x * q.z - q.y * q.w) * x + 2 * (q.y * q.z + q.x * q.w) * y + (1 - 2 * (q.x**2 + q.y**2)) * z
    return turned_x + t.x, turned_y + t.y, turned_z + t.z


class CameraToMap(Node):
    """Listens to the distances, and prints a line every second."""

    def __init__(self):
        super().__init__('camera_to_map')
        self.depth = None
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.create_subscription(Image, '/camera/depth_image', self.on_depth, 10)
        self.create_timer(1.0, self.on_timer)

    def on_depth(self, msg):
        """Run every time a new depth image arrives."""
        self.depth = depth_table(msg)

    def on_timer(self):
        """Run once a second."""
        if self.depth is None:
            self.get_logger().info('Waiting for the camera')
            return
        row, column = HEIGHT // 2, WIDTH // 2
        depth = float(self.depth[row, column])
        if not math.isfinite(depth):
            self.get_logger().info('Nothing in the middle of the image')
            return
        try:
            found = self.buffer.lookup_transform('map', 'camera_link', Time())
        except TransformException:
            self.get_logger().info('Waiting for the frames')
            return
        x, y, z = move_point(pixel_to_point(row, column, depth), found.transform)
        self.get_logger().info(f'{depth:.2f} m ahead. On the map: x={x:.2f} y={y:.2f}, height {z:.2f} m')


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(CameraToMap())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
