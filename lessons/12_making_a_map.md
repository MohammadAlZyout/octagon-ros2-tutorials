# 12. Making a map

You enter a strange house with a pencil and paper. You draw the walls that you see, walk on, and draw again. To draw, you must know where you stand. To know
where you stand, you look at your drawing. A robot does both at the same time. This is called **SLAM**: *simultaneous localization and mapping*.

You need the packages from [lesson 11](11_wheels_and_imu.md#install-what-part-3-needs).

## Watch the map grow

```bash
ros2 launch robot_navigation mapping.launch.py
```

**You should see** the house in Gazebo, and in RViz a piece of a map from above.

| Color | Meaning |
|---|---|
| Light | Free: a lidar beam went through here |
| Black | A wall, or something else that the lidar hit |
| Gray-green | Unknown: no beam was here yet |

Drive through all three rooms, in a second terminal:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

- Drive slowly, about 0.3. Turn slowly, too.
- Go through a door, on to the next room, and come back to the start through another door.
- Watch RViz, not Gazebo. The map tells you where you have not been yet.

## How it works

The program is `slam_toolbox`. For every new scan it does three things:

1. **Guess:** the filter of lesson 11 says where the robot is, more or less.
2. **Match:** move and turn the new scan a little, until its points lie on the walls that are already there. This is called **scan matching**.
3. **Draw:** add the scan to the map.

When you come back to a known place, `slam_toolbox` notices it, and spreads the small error over the whole way. This is a **loop closure**.

Look at the frames now:

```bash
ros2 run tf2_ros tf2_echo map odom
```

There is a new frame, `map`. The filter still says where the robot is in `odom`, and its error grows. `slam_toolbox` publishes how far `odom` is wrong. So the way
goes `map` → `odom` → `base_link`, and the robot is at the right place on the map.

## A map is a picture

```bash
ros2 topic echo --once /map --field info
```

**You should see** a resolution of 0.05, a width of about 200 and a height of about 160. The map is a grid of cells. Each cell is 5 × 5 cm: 200 × 0.05 = 10 m, as
wide as the house. It is called an **occupancy grid**.

| Value | Meaning |
|---|---|
| 0 | Free |
| 100 | Wall |
| -1 | Unknown |

You know such a table from [lesson 9](09_camera.md): an image with one number for each pixel. In image processing, a picture with only three gray values comes from
a **threshold**: below a limit it is free, above another limit it is a wall.

## Save your map

Leave everything running. In a new terminal:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/my_map
```

**You should see** `Map saved successfully`, and two new files in your home folder:

- `my_map.pgm` is the picture. Open it with a double click. Zoom in: you see the single cells.
- `my_map.yaml` says how large a cell is, and where the picture lies in the world.

## Your turn: read the map

Write a program that says what the map knows about one place: `free`, `wall` or `unknown`.

1. In the folder `robot_navigation/robot_navigation`, make a file `map_reader.py`.
2. Write `cell_of(x, y, origin_x, origin_y, resolution)`. It returns the column and the row.
3. Write `what_is_at(grid, x, y)`. It gets the whole message, and returns one of the three words. Outside of the map, the answer is `'unknown'`.
4. The node has two parameters, `x` and `y`, and listens to `/map`.

### The math you need: from meters to a cell

![A grid with its corner at (-2, -2.5): count the cells from the corner](images/grid.svg)

The cells are counted from the lower left corner of the map. That corner is not at (0, 0): the robot started there, somewhere in the middle. The message says
where the corner is, for example at x = -2 and y = -2.5. This is `info.origin`.

1. How far is the place from the corner? **Subtract** the corner: 0 - (-2) = 2 m.
2. How many cells are that? **Divide** by the size of a cell: 2 / 0.05 = 40.
3. Drop everything after the decimal point, with `math.floor`. This is the column. The row works the same with y.

The message has no table, only one long list: first the whole row 0, then row 1, and so on. So the place in the list is

```text
place = row × width + column
```

With 200 columns, row 2 and column 5 are at place 2 × 200 + 5 = 405.

**Careful:** in the message, row 0 is at the **bottom**, because y points up. In a picture, row 0 is at the top. `map_saver_cli` turns the picture for you.

**Hints**

- `info = grid.info` has `width`, `height`, `resolution` and `origin.position.x`. The list is `grid.data`.
- Test for the outside first. A negative number does not crash in Python: `grid.data[-1]` is the last value.
- A finished map is sent only once. To get a map that was sent before your program started, ask for it with this **QoS** (*quality of service*):

```python
from rclpy.qos import DurabilityPolicy, QoSProfile

keep = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
self.create_subscription(OccupancyGrid, '/map', self.on_map, keep)
```

**Check it**, after you drove through the house. At the very start, even the place under the robot is unknown: the lidar sits in front, and looks
ahead.

```bash
ros2 run robot_navigation map_reader --ros-args -p x:=0.0 -p y:=0.0        # the start: free
ros2 run robot_navigation map_reader --ros-args -p x:=4.6 -p y:=-1.2       # inside of the orange box
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_navigation
python3 -m pytest -k map_reader
```

The answer can take a few seconds. Stop the program with Ctrl+C.

What does it say about the inside of the box, and why? *(It is unknown. Light stops at the outside.)*

**Extra 1:** count the free cells. One cell is 0.05 × 0.05 = 0.0025 m². How large is the free floor of the house? Its three rooms have a little less than 80 m² together.

**Extra 2:** find and repair [bug 12](fix_the_bug.md).

## If it does not work

| You see | Do this |
|---|---|
| RViz says `Frame [map] does not exist` | Wait a few seconds. It goes away with the first map |
| Two Gazebo windows, or the robot does not start at x = 0 | An old simulation still runs. Closing the terminal window does not stop it. Run `pkill -f 'gz sim'`, and start again. Next time, stop with **Ctrl+C** |
| The map does not grow | It adds a scan only after 20 cm, or after a small turn. Drive on |
| Walls are double, or crooked | You turned too fast. Stop everything, start again, and drive slower |
| `Failed to spin map subscription` when you save | `mapping.launch.py` must still be running. Try once more |

**Next:** a robot with a map can find its own way: [lesson 13, going to a goal](13_going_to_a_goal.md).
