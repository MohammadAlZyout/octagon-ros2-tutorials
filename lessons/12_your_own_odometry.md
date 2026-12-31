# 12. Your own odometry

In [lesson 11](11_wheels_and_imu.md), the program `compare_positions` counted the wheels for you. Now you write this yourself: from two wheels to x, y and a heading. You don't
need any math before.

Start the house first:

```bash
ros2 launch robot_navigation house.launch.py rviz:=position
```

## Your turn: your own odometry

Work out the position yourself, from the wheels alone.

1. In the folder `robot_navigation/robot_navigation`, make a new file `my_odometry.py`. As a start, copy `nearest_obstacle.py` from `robot_basics`.
   Change the class name and the node name.
2. Listen to `/joint_states`. It says how far each wheel has turned since the start, in radians.
3. Write `wheel_step(left, right)`. It gets how far the wheels turned **since the last message**, in radians. It returns the distance in meters, and the turn in radians.
4. Write `next_position(x, y, heading, distance, turn)`. It returns the new x, y and heading.
5. Print the position once a second.

### The math you need: from wheels to a position

**One wheel.** An angle in radians times the radius is the distance on the floor. Our wheels have a radius of 0.045 m. After one full turn, 2 × π radians,
a wheel has rolled 2 × 3.14 × 0.045 = 0.28 m.

**Two wheels.** The middle of the robot is between them, so it drives the **average**:

![Two wheels: the middle drives the average, and the difference makes the turn](images/wheels.svg)

```text
distance = (left + right) / 2
turn     = (right - left) / distance between the wheels
```

Check it with easy numbers. Both wheels roll 0.3 m: the distance is 0.3 m, and the turn is 0. Now only the right wheel rolls 0.12 m: the distance is 0.06 m, and the
turn is 0.12 / 0.48 = 0.25 radians, about 14 degrees to the left.

**From steps to a position.** Every small step goes where the robot looks. This is the triangle of
[lesson 10](10_model_and_frames.md#the-math-you-need-from-distance-and-angle-to-x-and-y):

```text
x       = x + distance × cos(heading)
y       = y + distance × sin(heading)
heading = heading + turn
```

Adding many small steps is called **integration**. That is all it means here.

**Why a wrong heading is so bad:** you are wrong by only 5 degrees, and drive 10 m. Then you are 10 × sin(5°) = 0.87 m beside your place. A small wrong turn
grows with every meter.

**Hints**

- `angle = dict(zip(message.name, message.position))` gives you `angle['left_wheel_joint']` and `angle['right_wheel_joint']`.
- Remember the angles of the last message in `self.last`. At the first message there is none yet, so begin with `self.last = None`.
- The wheels are 0.48 m apart.

**Check it:** your numbers are the same as `wheels` in `compare_positions`, up to a few centimeters. Start your program before you drive.

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_navigation
python3 -m pytest -k my_odometry
```

**Extra 1:** take the turn from the IMU. A turning speed times the time since the last message is an angle.

**Extra 2:** find and repair [bug 11](fix_the_bug.md).

## If it does not work

| You see | Do this |
|---|---|
| `TypeError: 'NoneType' object is not subscriptable` | At the first message, `self.last` is still `None`. Ask `if self.last is not None` |
| Your numbers stay at 0 | Is the simulation running, and not paused? Do you drive? |
| The heading grows to thousands | You add the angle since the start. Add only the new part since the last message |
| The robot turns left, and your heading gets smaller | Left and right are mixed up. It is right minus left |

**Next:** wheels alone get lost, and even a filter's small errors still grow. The robot needs to look around: [lesson 13, making a map](13_making_a_map.md).
