"""Lesson 24: show what the network thinks the camera sees, while the robot drives.

    ros2 launch robot_vision photo.launch.py show:=dream
    ros2 run robot_vision dream

First run nerf.py. Then compare the topics /my_dream and /photo/image in RViz.
"""
import math

import numpy as np
import rclpy
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from robot_vision.depth_to_cloud import focal_length
from robot_vision.nerf import FOLDER, picture, SIZES, xp
from robot_vision.network import Network
from robot_vision.photo_points import DOWN, SIDE, UP, VIEW
from sensor_msgs.msg import Image

HEIGHT, WIDTH = 60, 80                  # small, so that the CPU is fast enough


def camera_place(x, y, yaw):
    """Return where the photo camera is, and its turn: right, down and ahead."""
    look, down = yaw + math.radians(90), math.radians(DOWN)
    place = np.array([x + SIDE * math.cos(look), y + SIDE * math.sin(look), UP])
    ahead = np.array([math.cos(look) * math.cos(down), math.sin(look) * math.cos(down), -math.sin(down)])
    right = np.array([math.sin(look), -math.cos(look), 0])
    return place, np.stack([right, np.cross(ahead, right), ahead])


class Dream(Node):
    """Knows only the place of the robot. The picture comes from the network."""

    def __init__(self):
        super().__init__('dream')
        self.network = Network(xp, SIZES)
        with np.load(FOLDER / 'network.npz') as file:
            self.network.tables = [xp.asarray(file[name]) for name in file.files]
        self.odom = None
        self.publisher = self.create_publisher(Image, '/my_dream', 10)
        self.create_subscription(Odometry, '/odom', self.on_odom, 1)
        self.create_timer(0.5, self.on_timer)
        self.get_logger().info('Dreaming. Drive the robot')

    def on_odom(self, msg):
        """Remember the newest place."""
        self.odom = msg

    def on_timer(self):
        """Ask the network for a picture from here."""
        if self.odom is None:
            return
        pose = self.odom.pose.pose
        place, turn = camera_place(pose.position.x, pose.position.y, 2 * math.atan2(pose.orientation.z, pose.orientation.w))
        view = picture(self.network, place, turn, focal_length(WIDTH, VIEW), HEIGHT, WIDTH)
        msg = Image(header=self.odom.header, height=HEIGHT, width=WIDTH, encoding='rgb8', step=WIDTH * 3)
        msg.data = view.tobytes()
        self.publisher.publish(msg)


def main():
    """Start the node and keep it running until Ctrl+C."""
    if not (FOLDER / 'network.npz').exists():
        print('There is no network yet. First run: python3 nerf.py')
        return
    rclpy.init()
    try:
        rclpy.spin(Dream())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
