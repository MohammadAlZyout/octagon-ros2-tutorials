# 9. Camera

The lidar sees one flat slice. The camera sees the whole picture, and ours also measures the distance of every pixel. Such a camera is called a
**depth camera**.

This is also your first step in two big topics. In **image processing**, a picture goes in, and a changed picture comes out. In **computer vision**, a
picture goes in, and an answer comes out: where is the box?

## See what it sees

```bash
ros2 launch octagon_sim sim.launch.py rviz:=camera
```

**You should see** three views of the same moment:

| View | Topic | What one pixel or point holds |
|---|---|---|
| Color image | `/camera/image` | Red, green and blue |
| Depth image | `/camera/depth_image` | A distance in meters. Dark is near, bright is far |
| Point cloud | `/camera/points` | A place in space, with a color |

And there is the blue box, which the lidar missed.

Behind the boxes there are holes. The camera cannot look through them, so it knows nothing about the space behind. Drive around a box, and the
hole moves. In computer vision, this is called **occlusion**.

The camera sees only a part of the room, about 86 degrees wide. This angle is its **field of view**. It takes 10 pictures a second: its **frame rate**.

**Add a camera yourself.** In any RViz window: **Add > By topic > /camera > /image > Image > OK**. The picture appears in its own panel. For the
points, add **/points > PointCloud2**. Open a display to change its settings, for example **Size (m)** or **Style**. An empty picture usually means a
wrong topic, or that the simulation is not running.

## An image is a table

```bash
ros2 topic echo --once /camera/image --field width
ros2 topic echo --once /camera/image --field height
ros2 run robot_basics image_center
```

**You should see** the color and the distance in the middle of the image.

Read [image_center.py](../robot_basics/robot_basics/image_center.py). An image message holds one long row of numbers. `color_table` turns it into a table, with **numpy**:

| You write | You get |
|---|---|
| `table[row, column]` | One pixel: red, green, blue |
| `table[:, :, 0]` | The red value of every pixel |
| `table.shape` | Height, width, 3 |

Row 0 is at the top, and column 0 is at the left.

Words that you will meet everywhere:

| Word | Meaning |
|---|---|
| **Pixel** | One small square of the image |
| **Resolution** | How many pixels: ours has 424 columns and 240 rows |
| **Channel** | One color alone: red, green or blue |
| **Grayscale** | An image with one number for each pixel, from black to white |
| **Threshold** | A limit: above it is yes, below it is no |
| **Mask** | An image with only yes (white) and no (black) |
| **Segmentation** | Separating an object from the background |
| **Centroid** | The middle point of an object |
| **Noise** | Wrong pixels that appear by accident |

## Your turn: find the orange box

Write a program that tells where the orange box is: -1 at the left edge of the image, 0 in the middle, and +1 at the right edge.

1. Copy `image_center.py` to `find_orange.py`. Change the class name and the node name. You need only the color image.
2. Write `orange_position(table)`. It returns the position, or `None` when there is no orange.
3. Print the answer once a second. Then turn the robot, and watch it change.

### The math you need: average, and a number from -1 to +1

- **Average:** add all numbers, and divide by how many there are. The average of 2, 4 and 9 is 15 / 3 = 5. Numpy does it with `.mean()`.
- **Scaling**, also called **normalizing:** an answer in pixels depends on the size of the image. An answer from -1 to +1 does not. First ask how far a point is from the middle, and
  then divide by the distance from the middle to the edge. An example with a ruler of 30 cm: the middle is 15. The point 24 is 9 to the right of it, and
  9 / 15 = 0.6. The point 0 gives -15 / 15 = -1.

**Hints**

- Orange means: much red, less green, almost no blue. Is red more than 1.5 times green, and green more than 1.5 times blue?
- Colors go only up to 255, and calculating with them can overflow. First write `table.astype(int)`.
- The answers to these two questions are your mask. `np.nonzero(orange)[1]` gives the columns of all its pixels. Their average is the centroid.
- A few orange pixels can be an accident. Ask for at least 20.

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_basics
python3 -m pytest -k find_orange
```

**One step further:** publish a `Twist` that turns toward the box. Then your robot looks at it, wherever it stands.

**Extra:** find and repair [bug 9](fix_the_bug.md).

Next: [the robot model and frames](10_model_and_frames.md).
