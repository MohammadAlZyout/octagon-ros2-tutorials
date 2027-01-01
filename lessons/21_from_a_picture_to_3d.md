# 21. From a picture to 3D

In [lesson 9](09_camera.md), the robot got a depth camera: every pixel knows its distance. In [lesson 17](17_see_and_drive.md), you turned **one** pixel into a place. Now you turn the
**whole picture** into 3D points, many times a second. And then the robot finds something that its lidar cannot see.

You need no graphics card for this lesson.

## Look at it first

*Is there no file `depth_to_cloud.py` in your copy? Click **Actions > Get new lessons > Run workflow** on GitHub. Then `git pull`, and build.*

```bash
ros2 launch robot_vision cloud.launch.py
```

In a second terminal:

```bash
ros2 run robot_vision depth_to_cloud
```

**You should see** the room in RViz, made of points. The color shows the height. The white points are the lidar.

Now look at the low box at the right. The camera points show it. But the white points go **over** it: the lidar is 41 cm above the floor, and the box is only 20 cm high. A robot with
only this lidar would drive into it!

## What does the camera measure?

Be careful with the word "distance". The depth picture does not hold the length of the line from the camera to the thing. It holds how far the thing is **straight ahead**.
Look at a flat wall in front of you: every pixel of the wall has the **same** depth, in the middle and at the edge.

This is practical: the depth is already our x.

## The math you need: a pixel becomes a point

You know this from lesson 17. The focal length of our camera is 227 pixels:

```text
x = depth
y = depth * (pixels left of the middle) / focal length
z = depth * (pixels above the middle) / focal length
```

Where does the 227 come from? The camera sees 86 degrees, so 43 degrees to each side. Half of the picture is 212 pixels. In this triangle, the tangent is the side divided by the way ahead:

```text
tan(43 degrees) = 212 / focal length
focal length = 212 / tan(43 degrees) = 212 / 0.9325 = 227
```

An example: row 20, column 312, depth 2.27 m. The middle is row 120, column 212.

| | Calculation | Result |
|---|---|---|
| x | 2.27 | 2.27 m ahead |
| y | 2.27 * (212 - 312) / 227 | -1 m: so 1 m to the **right** |
| z | 2.27 * (120 - 20) / 227 | 1 m **above** the camera |

Rows are counted from the top. So a small row number is high up.

## All pixels at once

Our picture has 240 * 424 = 101 760 pixels. A loop over all of them is too slow in Python. So we calculate with whole lists, as in [lesson 20](20_cpu_and_gpu.md).

Try it with a tiny picture: 2 rows, 3 columns. Make a file `tiny.py` in the folder `~/play`, and run it after every step.

```python
import numpy as np

depth = np.array([[2, 2, 4], [2, np.inf, 4]])
```

`np.inf` is infinity: here, the camera found nothing. We don't want this pixel.

```python
print(np.isfinite(depth))
```

**You should see** a mask: True everywhere, and one False.

```python
rows, columns = np.nonzero(np.isfinite(depth))
print(rows)
print(columns)
```

**You should see** `[0 0 0 1 1]` and `[0 1 2 0 2]`. Read them together, from top to bottom: row 0, column 0. Row 0, column 1. And so on. Row 1, column 1 is missing: that is the infinite one.

```python
x = depth[rows, columns]
print(x)
```

**You should see** `[2. 2. 4. 2. 4.]`: five pixels, and five distances. From now on, one line calculates all points.

The real function is the same, with y and z. Open [depth_to_cloud.py](../robot_vision/robot_vision/depth_to_cloud.py):

```python
def to_cloud(depth, focal):
    height, width = depth.shape
    rows, columns = np.nonzero(np.isfinite(depth))
    x = depth[rows, columns]
    y = x * (width / 2 - columns) / focal
    z = x * (height / 2 - rows) / focal
    return np.stack([x, y, z]).astype(np.float32)
```

`np.stack` puts the three lists on top of each other: three rows, and one column for each point. That is the same cloud as in lesson 20.

**Is a GPU faster here?** Measure, don't guess! On my laptop, `to_cloud` needs 1.0 ms on one CPU core, and 0.5 ms on the GPU, with the trip there and back. So the GPU is twice as fast. But a new
picture comes only every 100 ms, so both are more than fast enough, and we stay on the CPU.

## The math you need: level the cloud

Our camera looks 15 degrees **down**. So for the camera, the floor goes uphill! Before we ask "how high is it?", we turn the cloud back. You know this triangle from [lesson 10](10_model_and_frames.md), there seen
from above. Now we look from the side:

```text
new x = x * cos(15) + z * sin(15)
new z = z * cos(15) - x * sin(15)
```

Then we shift it to the place of the camera on the robot: 0.30 m ahead, and 0.71 m up.

An example: a point 2.65 m straight ahead of the camera, so x = 2.65 and z = 0.

| | Turn it | Shift it | Result |
|---|---|---|---|
| x | 2.65 * cos(15) = 2.56 | + 0.30 | 2.86 m ahead of the robot |
| z | -2.65 * sin(15) = -0.69 | + 0.71 | 0.02 m high: almost the floor |

`y` does not change: a camera that looks down still has the same left and right.

## Your turn: find low things

Write a program that warns of low things, which the lidar cannot see.

1. Make a new file `low_things.py` next to `depth_to_cloud.py`. Copy the node from there, and change its names. It needs no publisher.
2. Write `level(cloud)`. It gets a cloud measured from the camera, and returns the cloud measured from the robot: three rows again.
3. Write `low_things(cloud)`. It gets the level cloud, and returns x and y of the **nearest** low point. Is there none? Then it returns `None`.
4. Print the answer once a second.

Which points count?

| | From | To |
|---|---|---|
| x (ahead) | 0 m | 3 m |
| y (left and right) | -1.5 m | 1.5 m |
| z (up) | 0.05 m: the floor does not count | 0.35 m: the lidar sees everything higher |

**Hints**

- Import what exists: `from robot_vision.depth_to_cloud import focal_length, to_cloud`.
- `math.cos` and `math.sin` want radians: `math.radians(15)`.
- A mask is your friend, as in `safety_box`.
- A few wrong points can be an accident. Ask for at least 20.
- `np.argmin(list)` tells **where** the smallest number is.

**Check it:**

```bash
ros2 run robot_vision low_things
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_vision
python3 -m pytest -k low_things
```

**You should see** something low, about 2.4 m ahead and 0.9 m to the right. Drive slowly ahead: the number gets smaller.

Drive closer to the orange box, and the program warns of it, too. Why? Its lower part is also low! That is no mistake: the robot must not drive into it either way.

**One step further:** publish the level cloud, with `base_link` as its frame. In RViz, it must lie exactly on top of the other one. If it doesn't, your turn or your shift is wrong.

**Extra:** find and repair [bug 19](fix_the_bug.md).

## Good to know

- **The camera sees only what is in front of it.** The lidar looks almost all the way around. That is why robots have both.
- **Real depth cameras are not as good as ours.** Glass, mirrors, black things and bright sun make holes or wrong points. In the simulation, every pixel is right.
- **Real cameras tell you their focal length.** They publish it on a topic that often ends with `camera_info`, in the table `k`: the first number is the focal length in pixels.

## If it does not work

| You see | Do this |
|---|---|
| `No executable found` | Your copy is older than this lesson. Compare `robot_vision/setup.py` with [the newest one](https://github.com/MohammadAlZyout/octagon-ros2-tutorials/blob/main/robot_vision/setup.py), add the missing lines, and build |
| `'numpy.ndarray' object is not callable` | You wrote round brackets. A place in a table needs square ones: `depth[rows, columns]` |
| `Waiting for the camera` | Is the simulation running, and not paused? |
| No points in RViz | Does `depth_to_cloud` still run? The cloud is called `/my_cloud` |
| The floor looks like a hill | That is right before `level`, if you look from the camera. After `level`, check the signs in front of `sin` |
| Everything is upside down | Rows are counted from the top: `height / 2 - rows`, not the other way around |

Next: [two eyes](22_two_eyes.md).
