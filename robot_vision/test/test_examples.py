"""Checks that the finished examples of lessons 21 to 24 work."""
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


def test_network():
    """A tiny network learns a curve: y = x * x."""
    from robot_vision.network import Network, waves
    x = np.linspace(-1, 1, 100, dtype=np.float32)[:, None]
    inputs = waves(np, x, 2)
    assert inputs.shape == (100, 5)
    network = Network(np, [5, 32, 1])
    for _ in range(500):
        network.learn(2 * (network.ask(inputs) - x * x) / len(x), 0.01)
    assert abs(network.ask(inputs) - x * x).max() < 0.05


def test_nerf_slopes():
    """Change one answer of the network a little. Does the color change as much as the slopes say?"""
    pytest.importorskip('cv2')
    from robot_vision import nerf
    if not nerf.CPU:
        pytest.skip('this check runs on the CPU')

    class Fixed:
        """Has the same answers for every place."""

        tables = [np.zeros((51, 1))]
        answers = np.random.default_rng(5).normal(0, 1, (2 * nerf.PIECES, 4))

        def ask(self, numbers):
            return self.answers

    network, rays = Fixed(), np.array([[0, 1, 0], [1, 0, 0]], dtype=np.float32)
    goal = np.array([[0.2, 0.5, 0.9], [0.7, 0.1, 0.4]])
    seen, details = nerf.look(network, np.zeros((2, 3), dtype=np.float32), rays)
    found = nerf.slopes(2 * (seen - goal), details)
    for place in ((0, 0), (3, 3), (40, 3), (50, 1), (60, 3)):
        mistakes = []
        for change in (0.001, -0.001):
            network.answers[place] += change
            mistakes.append(((nerf.look(network, np.zeros((2, 3)), rays)[0] - goal)**2).sum())
            network.answers[place] -= change
        assert found[place] == pytest.approx((mistakes[0] - mistakes[1]) / 0.002, rel=0.01, abs=1e-6)
