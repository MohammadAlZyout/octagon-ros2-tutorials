# 5. Your first subscriber

A publisher talks. A **subscriber** listens. You don't ask for new messages: ROS 2 calls your function each time one arrives. Such a function
is a **callback**.

## Run it

```bash
ros2 run turtlesim turtlesim_node        # terminal 1
ros2 run turtle_basics wall_alarm        # terminal 2
ros2 run turtlesim turtle_teleop_key     # terminal 3: drive to a wall, then away from it
```

**You should see** in terminal 2, with your own numbers:

```text
[WARN] [...] [wall_alarm]: Close to a wall! x=7.1 y=10.1
[INFO] [...] [wall_alarm]: Safe again
```

## Read it

Open [wall_alarm.py](../turtle_basics/turtle_basics/wall_alarm.py).

| Part | What it does |
|---|---|
| `self.create_subscription(Pose, '/turtle1/pose', self.on_pose, 10)` | "Call `on_pose` for every `Pose` on this topic" |
| `on_pose(self, pose)` | The callback. `pose` is the new message |
| `near_wall(x, y)` | The math. It knows nothing about ROS, so it is easy to test |
| `self.was_near` | Remembers the last answer, so it prints only when something changes |

Without `was_near`, it would print about 60 lines a second.

**Try it:** change `MARGIN` to 3.0. Does the alarm come earlier or later?

## Your turn: a distance meter

Write a program that adds up how far the turtle has driven, and prints it once a second.

1. Copy `wall_alarm.py` to `distance_meter.py`. Change the class name and the node name.
2. Write a function `add_distance(total, old_x, old_y, x, y)`. It returns the old total plus the length of this small step.
3. In the callback, remember the last position. The first message has no "last", so take care of that.
4. Print the total from a timer, as in lesson 4.

### The math you need: the length of a step

The turtle goes from one point to the next. How long is this step? Draw it as a triangle: first the distance in x, then the distance in y. The step is the long
side. **Pythagoras** gives its length: square both short sides, add them, and take the square root.

An example: from (1, 1) to (4, 5).

```text
distance in x:   4 - 1 = 3
distance in y:   5 - 1 = 4
length:          square root of (3 × 3 + 4 × 4) = square root of 25 = 5
```

"Square" means a number times itself. "Square root" is the way back: the root of 25 is 5, because 5 × 5 = 25. In Python, `math.hypot(3, 4)` does all of
it, and gives `5.0`. It does not matter if a distance is negative, because a square never is.

Many short straight steps, added together, are almost exactly the distance along the curve.

**Check it:** run it together with `circle`. One full circle should add about 12.6, which is 2 × π × the radius: 6.28 × 2.

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials/turtle_basics
python3 -m pytest -k distance_meter
```

Then commit and sync it, as in lesson 3.

**Extra:** find and repair [bug 5](fix_the_bug.md).

Next: [services, parameters and launch files](06_services_parameters_launch.md).
