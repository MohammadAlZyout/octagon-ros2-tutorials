# 15. See it, and drive there

"Bring me the orange box!" For that, a robot must connect everything you learned: the camera finds the box, the frames say where it is, and Nav2 drives there.

## From a pixel to the map

```bash
ros2 launch robot_navigation goal.launch.py
```

Wait for `Managed nodes are active`. Then, in a second terminal:

```bash
ros2 run robot_missions camera_to_map
```

**You should see** how far the thing in the middle of the camera image is, and where on the map: x, y and the height. Send the robot to other places with **2D Goal Pose**, and
compare with the map.

Four steps lead from the picture to the wheels:

| Step | In | Out | From |
|---|---|---|---|
| 1. Find it | Image | Row and column | [Lesson 9](09_camera.md) |
| 2. Measure it | Row, column, distance | A point, seen from the camera | New |
| 3. Move it | A point, seen from the camera | A point on the map | [Lesson 10](10_model_and_frames.md) |
| 4. Drive | A place before this point | The robot moves | [Lesson 13](13_going_to_a_goal.md) |

## The math you need: from a pixel to meters

Hold your thumb in front of your eye. It is as large as a house far away! In a picture, near things are large, and far things are small. So a pixel alone says
only a **direction**. With the distance, it becomes a place.

Our picture is 424 pixels wide, and its middle is at 212. The box is at column 312, so 100 pixels to the right. How many meters are that?

There is one number that belongs to every camera: the **focal length**. For ours, it is about 227 pixels. It means: a thing that is 227 pixels beside the middle, is as far to the
side as it is ahead. The rest is the rule of three:

```text
side = distance * pixels / focal length
```

At a distance of 2.27 m: 2.27 * 100 / 227 = 1 m to the right. At twice the distance, the same pixel is 2 m to the right.

This model is called the **pinhole camera**. You find it in every book about computer vision. In [camera_to_map.py](../robot_missions/robot_missions/camera_to_map.py), the function
`pixel_to_point` does it, and `move_point` does step 3.

## Your turn: go to the orange box

1. Make a new file `go_to_orange.py`. You can use what exists:

```python
from robot_basics.image_center import color_table, depth_table
from robot_missions.camera_to_map import move_point, pixel_to_point
from robot_navigation.go_to import make_goal
```

2. Write `orange_middle(table)`: it returns the row and the column of the middle of everything orange, or `None`. It is almost your `find_orange.py`.
3. Write `stop_before(robot_x, robot_y, x, y, distance)`: it returns `x, y, degrees` of a place that far **before** the box, where the robot looks at the box.
4. The node listens to `/camera/image` and `/camera/depth_image`. When it sees the box, it sends **one** goal.

### The math you need: a place before the box

Why not simply drive to the box? Because there is already something: the box! Nav2 would give up.

First, which direction is the box? `math.atan2(y - robot_y, x - robot_x)` gives the angle from the robot to the box. The order is strange, but it is always this: first y, then x.

Then go back from the box, against this direction. This is the triangle of lesson 10 again:

```text
place x = x - distance * cos(angle)
place y = y - distance * sin(angle)
```

An example: the robot is at (0, 0), and the box at (3, 0). The angle is 0. With 1 m, the place is 3 - 1 * cos(0) = 2, and 0 - 1 * sin(0) = 0.

**Hints**

- A distance can be infinite, when the camera sees nothing. Ask with `math.isfinite`.
- Remember with `self.done` that you sent the goal. Otherwise you send ten goals a second.
- Look up two frames in `map`: `camera_link` for the point, and `base_link` for the place of the robot.
- From the start, the robot sees the box. Use a distance of 0.9 m.

**Check it:**

```bash
ros2 run robot_missions go_to_orange
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_missions
python3 -m pytest -k go_to_orange
```

**One step further:** what if there is no orange? Let the robot turn slowly, until it sees some.

**Extra:** find and repair [bug 15](fix_the_bug.md).

## If it does not work

| You see | Do this |
|---|---|
| `Waiting for the frames` | Nav2 is not ready, or `goal.launch.py` does not run |
| `Waiting for the camera` | Is the simulation running, and not paused? |
| Nav2 gives up | The place is too close to the box. Stop earlier |
| The place is far away from the box | Row and column mixed up? The row comes first |

**That was part 3.** Your robot knows where it is, draws a map, remembers a drive, and goes to something that it sees.

Next, in part 4: [a robot that decides](16_a_robot_that_decides.md).
