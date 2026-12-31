# 15. A goal from your program

In [lesson 14](14_going_to_a_goal.md), you clicked on the map. Now your own program sends the robot, from room to room, like a night guard.

Start the simulation, and wait for `Managed nodes are active`:

```bash
ros2 launch robot_navigation goal.launch.py
```

## Send the robot from the terminal

In a second terminal:

```bash
ros2 run robot_navigation go_to
```

**You should see** `Going to x=4.4 y=3.0`, then how far it still is, and at the end `Arrived`.

You know topics (tell everybody) and services (ask, and get an answer at once). Driving takes a long time, so there is a third kind, the **action**:

| Part of an action | Here |
|---|---|
| **Goal** | "Drive to this place" |
| **Feedback**, many times | "Still 3.1 m" |
| **Result**, once at the end | "Arrived", or "I gave up" |

```bash
ros2 action list
ros2 action info /navigate_to_pose
```

Open [go_to.py](../robot_navigation/robot_navigation/go_to.py). It never waits in a loop. It only says which function to call when an answer comes: `on_answer`,
`on_feedback` and `on_result`.

## Your turn: a patrol

A night guard walks from room to room. Write a program that sends the robot to at least three places, one after the other.

1. Copy `go_to.py` to `patrol.py`. Change the class name and the node name.
2. Change `PLACE` to a list `PLACES`, with `(x, y, degrees)` for every place.
3. In `__init__`, send the first place.
4. In `on_result`, send the next one, until the list is finished.

### The math you need: a direction as a quaternion

Nav2 wants to know where the robot should look at the end, and it wants it as a quaternion. When the robot only turns on the floor, two of its four numbers are 0,
and the other two are easy. Take **half** of the angle:

```text
z = sin(angle / 2)
w = cos(angle / 2)
```

For 90 degrees, half is 45 degrees: z = 0.71 and w = 0.71. For 0 degrees: z = 0 and w = 1. The function `make_goal` does this for you.

**Hints**

- Count with `self.number`. It starts at 0.
- Move the mouse over the map in RViz: with the tool **Publish Point**, or by reading the grid, you find x and y. The start is (0, 0), and one square of the grid is 1 m.
- Send the next goal only when the result of the last one is there.

**Check it:**

```bash
ros2 run robot_navigation patrol
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_navigation
python3 -m pytest -k patrol
```

**Extra 1:** let it patrol forever: after the last place comes the first one.

**Extra 2:** find and repair [bug 13](fix_the_bug.md).

## If it does not work

| You see | Do this |
|---|---|
| `Nav2 does not take this goal` | It is not ready. Wait for `Managed nodes are active` |
| `Going to ...`, and then nothing | Is `goal.launch.py` running? `go_to` waits for it |
| `Nav2 gave up`, or `Failed to create plan` | The goal is in a wall, too close to one, or outside of the map |
| It drives to the first place only | `on_result` must send the next one |

**That was part 3.** Your robot now knows where it is, draws a map, and drives to a goal by itself. These are the same programs that real robots use.

Next, in part 4: [record and replay](16_record_and_replay.md).
