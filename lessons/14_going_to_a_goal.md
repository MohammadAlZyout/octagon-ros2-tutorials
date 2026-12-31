# 14. Going to a goal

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

This map comes with the lesson. To use your own one from lesson 13:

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

**Try it:** click a goal inside a wall. What does the terminal say?

## If it does not work

| You see | Do this |
|---|---|
| `Nav2 gave up`, or `Failed to create plan` | The goal is in a wall, too close to one, or outside of the map |
| Two Gazebo windows, or the robot does not start at x = 0 | An old simulation still runs. Closing the terminal window does not stop it. Run `pkill -f 'gz sim'`, and start again. Next time, stop with **Ctrl+C** |
| The red points of the lidar are not on the walls | The robot is wrong about its place. Use **2D Pose Estimate** |

Next: no more clicks. [A goal from your program](15_a_goal_from_your_program.md).
