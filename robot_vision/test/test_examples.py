"""Checks that the finished example of lesson 21 works."""
import numpy as np
import pytest
from robot_vision.depth_to_cloud import focal_length, to_cloud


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
