"""Lesson 21: turn the depth picture into a cloud of 3D points, all pixels at once.

    ros2 run robot_vision depth_to_cloud

Look at the topic /my_cloud in RViz.
"""
import math
import time

import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from robot_basics.image_center import depth_table
from sensor_msgs.msg import Image, PointCloud2
from sensor_msgs_py.point_cloud2 import create_cloud_xyz32

VIEW = 86                                   # the camera sees so many degrees from left to right


def focal_length(width, view=VIEW):
    """Return the focal length in pixels."""
    return (width / 2) / math.tan(math.radians(view) / 2)


def to_cloud(depth, focal):
    """Return three rows: x (ahead), y (left) and z (up), in meters, measured from the camera."""
    height, width = depth.shape
    rows, columns = np.nonzero(np.isfinite(depth))      # only pixels where the camera measured something
    x = depth[rows, columns]
    y = x * (width / 2 - columns) / focal
    z = x * (height / 2 - rows) / focal
    return np.stack([x, y, z]).astype(np.float32)


class DepthToCloud(Node):
    """Listens to the depth picture, and publishes our own cloud."""

    def __init__(self):
        super().__init__('depth_to_cloud')
        self.cloud = None
        self.milliseconds = 0.0
        self.publisher = self.create_publisher(PointCloud2, '/my_cloud', 10)
        self.create_subscription(Image, '/camera/depth_image', self.on_depth, 10)
        self.create_timer(1.0, self.on_timer)

    def on_depth(self, msg):
        """Run every time a new depth picture arrives."""
        depth = depth_table(msg)
        start = time.perf_counter()
        self.cloud = to_cloud(depth, focal_length(msg.width))
        self.milliseconds = (time.perf_counter() - start) * 1000
        self.publisher.publish(create_cloud_xyz32(msg.header, self.cloud.T))    # .T: one line for each point

    def on_timer(self):
        """Run once a second."""
        if self.cloud is None:
            self.get_logger().info('Waiting for the camera')
            return
        self.get_logger().info(f'{self.cloud.shape[1]} points in {self.milliseconds:.1f} ms')


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(DepthToCloud())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
