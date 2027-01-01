"""Checks that the finished examples of lessons 21 to 23 work."""
import numpy as np
import pytest
from robot_vision.depth_to_cloud import focal_length, to_cloud
from robot_vision.two_eyes import all_jumps, to_depth


def test_focal_length():
    """The example of the lesson: 86 degrees and 424 pixels."""
    assert focal_length(424) == pytest.approx(227, abs=0.5)


def test_to_cloud():
    """One pixel in a picture without anything else: 1 m to the right, and 1 m up."""
    depth = np.full((240, 424), np.inf, dtype=np.float32)
    depth[20, 312] = 2.27
    cloud = to_cloud(depth, 227)
    assert cloud.shape == (3, 1)
    assert cloud[:, 0] == pytest.approx((2.27, -1.0, 1.0), abs=0.001)


def test_all_jumps():
    """The right eye sees everything 7 pixels farther to the left. The plain part has no answer."""
    left = np.random.default_rng(1).uniform(0, 255, (60, 120)).astype(np.float32)
    left[:20] = 128
    right = np.roll(left, -7, axis=1)
    jumps = all_jumps(left, right)
    assert (jumps[30:50, 60:110] == 7).all()
    assert (jumps[5:15, 60:110] == 0).all()


def test_to_depth():
    """A jump of 10 pixels is 2.72 m. No jump is no answer."""
    depth = to_depth(np.array([[10, 0]], dtype=np.float32), 227)
    assert depth[0, 0] == pytest.approx(2.724)
    assert depth[0, 1] == np.inf


def test_photo_points():
    """Two places on a circle look at the same 3D points. So the points come back from the pixels."""
    pytest.importorskip('cv2')              # OpenCV is not on the computer that gives the score
    from robot_vision.photo_points import camera_matrix, camera_turn, meet, to_pixels
    points = np.random.default_rng(2).uniform((-0.3, 1.6, 0.1), (0.3, 2.2, 1.1), (200, 3)).T
    lens = np.array([[focal_length(800, 60), 0, 400], [0, focal_length(800, 60), 300], [0, 0, 1]])
    matrices = [camera_matrix(place, lens) for place in ((0, 0, 0), (0.25, 0.02, np.radians(7.5)))]
    pixels = [to_pixels(matrix, points)[0] for matrix in matrices]
    found, good = meet(*matrices, *pixels)
    assert good.all()
    assert found == pytest.approx(points, abs=0.001)
    turn, fits = camera_turn(*pixels, lens)
    assert turn == pytest.approx(7.5, abs=0.1)
    assert fits.mean() > 0.95
