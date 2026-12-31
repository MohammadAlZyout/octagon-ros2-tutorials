# 13. Going to a goal

Until now, you were the driver. In this lesson, you click on a place on the map, and the robot drives there by itself.

You need the packages from [lesson 11](11_wheels_and_imu.md#install-what-part-3-needs).

## One click

```bash
ros2 launch robot_navigation goal.launch.py
```

**You should see** the whole map in RViz, with colors around the walls, and the robot in it. Wait until the terminal says `Managed nodes are active`. Then:

1. In the top bar of RViz, click **2D Goal Pose**.
2. On the map, click a free place in another room, **hold** the button, and pull a little. The arrow says where the robot should look at the end.
3. Let go.

**You should see** a green line from the robot to the goal, and then the robot drives along it, through the doors.

This map comes with the lesson. To use your own one from lesson 12:

```bash
ros2 launch robot_navigation goal.launch.py map:=$HOME/my_map.yaml
```

## Who does what

The system is called **Nav2**. It is a team of programs. Their settings are in [navigation.yaml](../robot_navigation/config/navigation.yaml), in the same order:

| Program | Its question |
|---|---|
| `map_server` | What does the house look like? |
| `amcl` | Where on the map am I? |
| `planner_server` | What is the best way to the goal? |
| `controller_server` | Which speed do the wheels need now, to stay on the way? |
| `behavior_server` | I am stuck. What now? Turn, wait, or drive back |
| `bt_navigator` | Who is next? It is the boss of the others |

### Where on the map am I?

`amcl` makes hundreds of guesses. You see them as small blue arrows. For each guess it asks: *if I stood here, would the lidar see what it sees now?* Bad guesses
disappear, and good ones get company. After a few meters, all arrows are close together. This is a **particle filter**.

**Try it:** lie to the robot. Click **2D Pose Estimate**, and give it a wrong place. The arrows jump there. Then click again, and show it the right place. On
a real robot, this is the first thing you do.

### Which way is the best?

The colors are the **costmap**. Every cell of the map has a price. A wall costs so much that no way goes through it, and near a wall it is expensive. The
planner looks for the cheapest way, not the shortest one. That is why the robot stays away from corners.

### Something new in the way

In Gazebo, put a box in front of the robot: click the box in the row of shapes, and then a free place on the floor. Send the robot past it.

**You should see** new colors in RViz where the box is, and a green line that goes around it. The box is not on the map. The lidar sees it.

Careful: a box lower than 40 cm is invisible for the lidar, as in [lesson 8](08_lidar.md). For this, a real robot uses its camera, too.

## A goal from your program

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
| Two Gazebo windows, or the robot does not start at x = 0 | An old simulation still runs. Closing the terminal window does not stop it. Run `pkill -f 'gz sim'`, and start again. Next time, stop with **Ctrl+C** |
| The red points of the lidar are not on the walls | The robot is wrong about its place. Use **2D Pose Estimate** |

**That was part 3.** Your robot knows where it is, draws a map, and drives to a goal by itself. These are the same programs that real robots use.

Next: [record and replay](14_record_and_replay.md).
