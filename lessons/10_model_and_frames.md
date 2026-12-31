# 10. The robot model and frames

"There is an obstacle at 2 meters." 2 meters from what? From the lidar, the camera, or the middle of the robot? Every measurement needs a
place. In ROS 2 such a place is called a **frame**.

## Look at the model

Close the simulation first. Then:

```bash
ros2 launch octagon_sim view_robot.launch.py
```

**You should see** the robot in RViz, with a small cross at every frame. Red is x (forward), green is y (left), and blue is z (up). The sliders turn the wheels.

| Frame | Where it is |
|---|---|
| `base_link` | In the middle of the robot, on the floor |
| `lidar_link` | In the lidar |
| `camera_link` | In the camera. It looks down a little |

In the panel **Displays**, `Robot` has the type **RobotModel**, and `Frames` has the type **TF**. In your own RViz window, add them with
**Add > By display type**.

When you stop it with Ctrl+C, red lines say `process has died`. That is only your Ctrl+C.

## Read the model

The robot is one text file: [octagon.urdf.xacro](../octagon_sim/urdf/octagon.urdf.xacro). A **link** is a part. A **joint** says where a part sits on another one:

```xml
<joint name="lidar_joint" type="fixed">
  <parent link="base_link"/><child link="lidar_link"/>
  <origin xyz="${lidar_x} 0 ${lidar_z}"/>
</joint>
```

**Try it:** near the top of the file, change `lidar_z` from 0.41 to 0.90. Save, and start the view again. Then change it back.

## Ask ROS 2 where something is

Close the view, and start the simulation:

```bash
ros2 launch octagon_sim sim.launch.py rviz:=frames
ros2 run tf2_ros tf2_echo base_link lidar_link        # in a second terminal
```

**You should see** `Translation: [0.300, 0.000, 0.410]`. The lidar is 30 cm in front of the middle, and 41 cm above the floor. Before that, it can say
`frame does not exist`: it only waits for the first message.

Ask for `camera_link`, too. The camera is turned: about 15 degrees down. You find cos(15°) = 0.966 and sin(15°) = 0.257 in the **Matrix**, and the shift in
its last column. What that means comes in [the math below](#turned-frames).

One more frame appears here: `odom`. It stays where the robot started, while the robot moves away from it. So "where is the robot?" means "where is
`base_link` in `odom`?"

```bash
ros2 run robot_basics robot_position
```

Drive, and watch the numbers. In [robot_position.py](../robot_basics/robot_basics/robot_position.py), `lookup_transform('odom', 'base_link', ...)` asks this question. The system
that answers it is called **tf2**.

`odom` comes from counting wheel turns. When the wheels slip, it is wrong, and nobody notices. Part 3 is about that.

## Your turn: where is the obstacle?

The lidar gives a distance and an angle, measured from the lidar. Find the same point, measured from `base_link`.

1. Copy `nearest_obstacle.py` to `obstacle_position.py`. Change the class name and the node name.
2. Write `in_base_link(distance, angle)`. It returns x and y in meters.
3. Find the nearest reading in **all** directions, and print its x and y once a second.

### The math you need: from distance and angle to x and y

The lidar says "4 meters away, 30 degrees to the left". But how far ahead is that, and how far to the left? Draw a triangle:

![A triangle: x is distance times cos(angle), y is distance times sin(angle)](images/triangle.svg)

- **cos** (cosine) of the angle says which part of the distance goes ahead, along x.
- **sin** (sine) of the angle says which part goes to the side, along y.

You don't calculate them by hand. Python does it: `math.cos(math.radians(30))` is about 0.87, and `math.sin(math.radians(30))` is 0.5. So the point is
4 × 0.87, about 3.5 m ahead, and 4 × 0.5 = 2 m to the left.

Check it with two easy angles. At 0 degrees, cos is 1 and sin is 0: everything is ahead. At 90 degrees, cos is 0 and sin is 1: everything is to the left.
`math.cos` and `math.sin` want radians, and the lidar already gives radians.

**From one frame to another:** when two frames look in the same direction, you only add the distance between them. A friend stands 2 m in front of you, and
sees a tree 5 m ahead of them. From you, it is 2 + 5 = 7 m ahead.

#### Turned frames

For this exercise, adding is enough. But what if the friend is turned, too? Then **first turn the point, and then add**.

Your friend is turned 30 degrees to the left, and sees a ball "4 ahead, and 1 to the left". Walk there in two steps:

![Two walks: 4 along the turned x arrow, then 1 along the turned y arrow](images/turn.svg)

- 4 along the friend's x: this is the triangle from above, 3.5 and 2.
- 1 along the friend's y. This arrow is turned, too. It goes 0.5 **back**, and 0.87 up.
- Add both walks: x = 3.5 - 0.5 = 3, and y = 2 + 0.87, about 2.9.

The same with letters:

```text
new x = x × cos(angle) - y × sin(angle)
new y = x × sin(angle) + y × cos(angle)
```

These four numbers in a small table are a **rotation matrix**. Its first column says where the x arrow points, and its second column where the y arrow points:

```text
cos  -sin
sin   cos
```

If the friend also stands at another place, for example at (2, 1), add it at the end: (3 + 2, 2.9 + 1) = (5, 3.9). A turn and a shift together are called a
**transform**. tf2 stores one for every arrow between two frames, in 3D.

Do you wonder about the four numbers in `robot_position.py`? A **quaternion** is another way to write a direction in space. You don't have to calculate with
it: the function `heading` turns it into degrees.

**Hints**

- From the lidar: x is `distance * math.cos(angle)`, and y is `distance * math.sin(angle)`.
- The lidar sits 0.30 m in front of `base_link`, and is not turned.

**Check it:** at the start point, the nearest obstacle is the green pillar, at about x = 2.35 and y = 1.75.

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_basics
python3 -m pytest -k obstacle_position
```

**Extra:** find and repair [bug 10](fix_the_bug.md).

**That was part 2.** Your robot drives, sees and knows where its parts are. **Next:** write a node yourself, from an empty file: [line by line](line_by_line.md). Then in
part 3, the robot finds out where it is, and draws a map: [lesson 11](11_wheels_and_imu.md).
