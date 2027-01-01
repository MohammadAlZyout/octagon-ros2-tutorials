"""Lesson 23: drive around a thing, take photos, and turn them into 3D points.

    ros2 run robot_vision photo_points

Look at the topics /my_pairs and /my_cloud in RViz. The photos are in the folder ~/stone_photos.
"""
from collections import deque
import math
from pathlib import Path

import cv2
import numpy as np
import rclpy
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from robot_basics.image_center import color_table
from robot_vision.depth_to_cloud import focal_length
from sensor_msgs.msg import Image, PointCloud2, PointField
from sensor_msgs_py.point_cloud2 import create_cloud

VIEW = 60                   # the photo camera sees so many degrees from left to right
STEP = 0.20                 # a new photo after so many meters
SIDE, UP = 0.20, 0.85       # where the camera is on the robot, in meters
DOWN = 8                    # it looks so many degrees down


def special_points(photo):
    """Return the places of the special points, and 128 numbers that describe each one."""
    places, numbers = cv2.SIFT_create(3000).detectAndCompute(cv2.cvtColor(photo, cv2.COLOR_RGB2GRAY), None)
    return np.array([p.pt for p in places]), numbers


def find_pairs(numbers1, numbers2):
    """Return which point of photo 1 belongs to which point of photo 2."""
    both = cv2.BFMatcher().knnMatch(numbers1, numbers2, k=2)        # the best partner, and the second best
    sure = [best for best, second in both if best.distance < 0.75 * second.distance]
    return np.array([p.queryIdx for p in sure], dtype=int), np.array([p.trainIdx for p in sure], dtype=int)


def camera_turn(points1, points2, lens):
    """Return how many degrees the camera turned, and which pairs fit to this movement."""
    matrix, fits = cv2.findEssentialMat(points1, points2, lens, cv2.RANSAC, 0.999, 1.0)
    _, turn, _, _ = cv2.recoverPose(matrix, points1, points2, lens, mask=fits.copy())
    return math.degrees(np.linalg.norm(cv2.Rodrigues(turn)[0])), fits.ravel() > 0


def camera_matrix(place, lens):
    """Return the matrix that turns a 3D point into a pixel. The place is x, y and yaw of the robot."""
    x, y, yaw = place
    look, down = yaw + math.radians(90), math.radians(DOWN)
    position = np.array([x + SIDE * math.cos(look), y + SIDE * math.sin(look), UP])
    ahead = np.array([math.cos(look) * math.cos(down), math.sin(look) * math.cos(down), -math.sin(down)])
    right = np.array([math.sin(look), -math.cos(look), 0])
    turn = np.stack([right, np.cross(ahead, right), ahead])         # right, down and ahead in the photo
    return lens @ np.column_stack([turn, -turn @ position])


def to_pixels(matrix, points):
    """Return where the camera sees these 3D points, and how far ahead they are."""
    right, down, ahead = matrix @ np.vstack([points, np.ones(points.shape[1])])
    return np.stack([right / ahead, down / ahead], axis=1), ahead


def meet(matrix1, matrix2, points1, points2):
    """Return the 3D points where the rays of both photos meet, and which of them are good."""
    points = cv2.triangulatePoints(matrix1, matrix2, points1.T, points2.T)
    points = points[:3] / points[3]
    good = np.isfinite(points).all(axis=0)
    for matrix, pixels in ((matrix1, points1), (matrix2, points2)):
        again, ahead = to_pixels(matrix, points)                    # look at the 3D point again: same pixel?
        good &= (np.linalg.norm(again - pixels, axis=1) < 2) & (ahead > 0.3) & (ahead < 6)
    return points, good


class PhotoPoints(Node):
    """Takes a photo after every step, and compares it with the photo before."""

    def __init__(self):
        super().__init__('photo_points')
        self.places = deque(maxlen=30)      # the last places of the robot
        self.before = None                  # the photo before: picture, place, special points, numbers
        self.cloud = []
        self.count = 0
        self.folder = Path.home() / 'stone_photos'
        self.folder.mkdir(exist_ok=True)
        for old in self.folder.glob('[0-9][0-9][0-9].jpg'):         # the photos of the last time
            old.unlink()
        self.cloud_publisher = self.create_publisher(PointCloud2, '/my_cloud', 10)
        self.pairs_publisher = self.create_publisher(Image, '/my_pairs', 10)
        self.create_subscription(Odometry, '/odom', self.on_odom, 10)
        self.create_subscription(Image, '/photo/image', self.on_photo, 1)
        self.get_logger().info('Ready. Now drive around the stone head')

    def on_odom(self, msg):
        """Remember where the wheels say we are, and when."""
        place = msg.pose.pose
        yaw = 2 * math.atan2(place.orientation.z, place.orientation.w)
        self.places.append((Time.from_msg(msg.header.stamp).nanoseconds, (place.position.x, place.position.y, yaw)))

    def on_photo(self, msg):
        """Keep the photo, if the robot drove far enough."""
        if not self.places:
            return
        moment = Time.from_msg(msg.header.stamp).nanoseconds
        place = min(self.places, key=lambda old: abs(old[0] - moment))[1]       # where we were at this moment
        if self.before and math.dist(place[:2], self.before[1][:2]) < STEP:
            return
        photo = color_table(msg)
        self.count += 1
        cv2.imwrite(str(self.folder / f'{self.count:03}.jpg'), cv2.cvtColor(photo, cv2.COLOR_RGB2BGR))
        new = (photo, place, *special_points(photo))
        if self.before:
            self.compare(self.before, new, msg)
        self.before = new

    def compare(self, old, new, msg):
        """Find the pairs of two photos, and the 3D points that they give."""
        focal = focal_length(msg.width, VIEW)
        lens = np.array([[focal, 0, msg.width / 2], [0, focal, msg.height / 2], [0, 0, 1]])
        first, second = find_pairs(old[3], new[3])
        if len(first) < 20:
            self.get_logger().warning(f'Photo {self.count}: only {len(first)} pairs')
            return
        points1, points2 = old[2][first], new[2][second]
        turn, fits = camera_turn(points1, points2, lens)
        points, good = meet(camera_matrix(old[1], lens), camera_matrix(new[1], lens), points1, points2)
        good &= fits
        colors = new[0][points2[good, 1].astype(int), points2[good, 0].astype(int)]
        self.cloud.append(np.column_stack([points[:, good].T, colors]))
        wheels = math.degrees(math.remainder(new[1][2] - old[1][2], 2 * math.pi))
        self.get_logger().info(f'Photo {self.count}: {len(first)} pairs, {good.sum()} points. '
                               f'Turned by {turn:.1f} degrees, the wheels say {wheels:.1f}')
        self.show(new[0], points1[good], points2[good], msg)

    def show(self, photo, points1, points2, msg):
        """Publish the photo with a line for every pair, and the whole cloud."""
        picture = photo.copy()
        for start, end in zip(points1.astype(int), points2.astype(int)):
            cv2.line(picture, start.tolist(), end.tolist(), (255, 140, 0), 2)
            cv2.circle(picture, end.tolist(), 3, (80, 255, 120), -1)
        out = Image(header=msg.header, height=msg.height, width=msg.width, encoding='rgb8', step=msg.width * 3)
        out.data = picture.tobytes()
        self.pairs_publisher.publish(out)
        cloud = np.concatenate(self.cloud)
        red, green, blue = cloud[:, 3:].astype(np.uint32).T
        table = np.zeros(len(cloud), dtype=[('x', 'f4'), ('y', 'f4'), ('z', 'f4'), ('rgb', 'u4')])
        table['x'], table['y'], table['z'] = cloud[:, :3].T
        table['rgb'] = red * 65536 + green * 256 + blue             # three colors in one number
        fields = [PointField(name=name, offset=4 * i, datatype=PointField.FLOAT32 if i < 3 else PointField.UINT32, count=1)
                  for i, name in enumerate(table.dtype.names)]
        header = msg.header
        header.frame_id = 'odom'
        self.cloud_publisher.publish(create_cloud(header, fields, table))


def main():
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init()
    try:
        rclpy.spin(PhotoPoints())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
