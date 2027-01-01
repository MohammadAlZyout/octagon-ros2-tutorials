"""Lesson 22: measure the distance of every pixel with two normal cameras, like a person with two eyes.

    ros2 run robot_vision two_eyes

Look at the topics /my_depth and /my_cloud in RViz.
"""
import time

import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from robot_basics.image_center import color_table
from robot_vision.depth_to_cloud import focal_length, to_cloud
from sensor_msgs.msg import Image, PointCloud2
from sensor_msgs_py.point_cloud2 import create_cloud_xyz32

EYES = 0.12                 # from the left eye to the right eye, in meters
SIZE = 9                    # we compare pieces of 9 x 9 pixels
LARGEST = 48                # the largest jump that we try, in pixels


def gray(color):
    """Return one number for each pixel, from 0 (black) to 255 (white)."""
    return color.astype(np.float32).mean(axis=2)


def piece_sum(table):
    """Return, for every pixel, the sum of the piece around it."""
    half = SIZE // 2
    total = np.pad(table, ((half + 1, half), (half + 1, half))).cumsum(axis=0).cumsum(axis=1)
    return total[SIZE:, SIZE:] - total[:-SIZE, SIZE:] - total[SIZE:, :-SIZE] + total[:-SIZE, :-SIZE]


def all_jumps(left, right):
    """Return the jump of every pixel of the left picture. 0 means: we don't know."""
    smallest = np.full(left.shape, np.inf)
    jumps = np.zeros(left.shape, dtype=np.float32)
    for jump in range(1, LARGEST + 1):
        difference = np.full(left.shape, 255.0)                         # outside of the right picture
        difference[:, jump:] = abs(left[:, jump:] - right[:, :-jump])   # all pixels at once
        total = piece_sum(difference)
        better = total < smallest
        smallest[better] = total[better]
        jumps[better] = jump
    pixels = SIZE * SIZE
    contrast = piece_sum(left.astype(float)**2) / pixels - (piece_sum(left.astype(float)) / pixels)**2
    jumps[contrast < 4] = 0                     # a plain piece fits everywhere, so it tells us nothing
    jumps[smallest > 20 * pixels] = 0           # nothing fits well
    return jumps


def to_depth(jumps, focal):
    """Return the distance straight ahead in meters, or infinity where we don't know."""
    depth = np.full(jumps.shape, np.inf, dtype=np.float32)
    known = jumps > 0
    depth[known] = focal * EYES / jumps[known]
    return depth


class TwoEyes(Node):
    """Listens to both eyes, and publishes our own depth picture and cloud."""

    def __init__(self):
        super().__init__('two_eyes')
        self.left = None
        self.text = 'Waiting for the two eyes'
        self.depth_publisher = self.create_publisher(Image, '/my_depth', 10)
        self.cloud_publisher = self.create_publisher(PointCloud2, '/my_cloud', 10)
        self.create_subscription(Image, '/left/image', self.on_left, 1)
        self.create_subscription(Image, '/right/image', self.on_right, 1)
        self.create_timer(1.0, self.on_timer)

    def on_left(self, msg):
        """Remember the newest left picture."""
        self.left = msg

    def on_right(self, msg):
        """Compare the two pictures, if they were taken at the same moment."""
        if self.left is None or self.left.header.stamp != msg.header.stamp:
            return
        start = time.perf_counter()
        focal = focal_length(msg.width)
        depth = to_depth(all_jumps(gray(color_table(self.left)), gray(color_table(msg))), focal)
        milliseconds = (time.perf_counter() - start) * 1000
        known = np.isfinite(depth).mean() * 100
        self.text = f'{known:.0f} % of the pixels have a distance, {milliseconds:.0f} ms'
        picture = Image(header=self.left.header, height=msg.height, width=msg.width, encoding='32FC1', step=msg.width * 4)
        picture.data = depth.tobytes()
        self.depth_publisher.publish(picture)
        self.cloud_publisher.publish(create_cloud_xyz32(self.left.header, to_cloud(depth, focal).T))

    def on_timer(self):
        """Run once a second."""
        self.get_logger().info(self.text)


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(TwoEyes())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
