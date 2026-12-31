# 16. Record and replay

Your robot did something strange, but only once. What happened? With a recording, you can look again, as often as you like. ROS 2 records **messages**, not
pictures. Such a recording is called a **bag**.

This is how real teams work: one person drives the robot for an hour, and everybody uses the recording for weeks.

You need the packages from [lesson 11](11_wheels_and_imu.md#install-what-part-3-needs).

*Is there no folder `robot_missions` in your copy? On the GitHub page of your copy, click **Actions > Get new lessons > Run workflow**. Then `git pull`, and
build: `cd ~/ros2_ws && colcon build --symlink-install`.*

## Record a drive

Three terminals:

```bash
ros2 launch robot_navigation house.launch.py
```

```bash
cd ~
ros2 bag record -o my_drive --topics /odometry/filtered /lidar/scan /imu /tf /tf_static /robot_description
```

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Drive for about half a minute, and also come back to the start. Then stop the recording with **Ctrl+C**, and look at it:

```bash
ros2 bag info my_drive
```

**You should see** the duration, and for each topic the number of messages. Divide this number by the duration: that is the rate of the topic. `/lidar/scan` has
about 10 a second.

Why did we not record the camera? One picture has 424 x 240 pixels with 3 colors, so about 300 000 bytes. With 10 pictures a second, that is 3 MB every second,
and more than 10 GB in an hour.

## Replay it

Stop the simulation with **Ctrl+C**. There is no robot now! Then open RViz with the view of lesson 11:

```bash
rviz2 -d ~/ros2_ws/src/octagon-ros2-tutorials/robot_navigation/config/position.rviz
```

```bash
cd ~
ros2 bag play my_drive
```

**You should see** the robot drive again, exactly as before. RViz cannot tell the difference. No program can: a message is a message.

| Try it | It means |
|---|---|
| `ros2 bag play my_drive --rate 2` | Twice as fast |
| `ros2 bag play my_drive --loop` | Again and again |
| `ros2 bag play my_drive --start-offset 10` | Without the first 10 seconds |

**The robot stands still the second time?** Every message has its time in it. The second replay starts at the beginning, so its messages are older than what RViz
already knows, and RViz ignores them. Click **Reset** at the bottom left. Now RViz forgets the old times, and the robot drives.

**Never replay speed commands to a real robot.** That is why `/cmd_vel` is not in our recording: whoever replays it would drive the robot.

## Read it with Python

```bash
ros2 run robot_missions read_bag ~/my_drive
```

**You should see** where the robot was, one line for every second. Open [read_bag.py](../robot_missions/robot_missions/read_bag.py). You need only its function `positions`:
it gives you a list, and every row is `(time, x, y)`.

## Your turn: a trip report

A car can tell how far you drove, and how fast. Write a program that does the same with a recording.

1. Make a new file `trip_report.py` next to `read_bag.py`. Start with `from robot_missions.read_bag import positions`.
2. Write `distance_driven(rows)`: the length of the way, in meters.
3. Write `average_speed(rows)`: distance divided by time.
4. Write `top_speed(rows)`: the highest speed.
5. Write `main()`: it reads the name of the recording as `read_bag.py` does, and prints all of it.

### The math you need: many small steps

You drive 5 m ahead, and 5 m back. How far did you drive? 10 m. But the last place is the first place! So the distance between start and end says nothing.

Add the small steps instead. Each step is a small triangle, as in [lesson 5](05_subscriber.md): `math.hypot(next_x - x, next_y - y)`.

`zip(rows, rows[1:])` gives you every row together with the next one.

### Speed

Speed is distance divided by time: 2 m in 4 s are 2 / 4 = 0.5 m/s.

For the top speed, do not compare two neighbors. They are only 0.03 s apart, and a tiny error becomes a large speed: 1 cm in 0.03 s is already 0.33 m/s. Take
parts of at least half a second, and find the fastest part.

**Hint:** what if there is only one row? Then the time is 0, and nobody can divide by 0. Return `0.0`.

**Check it:**

```bash
ros2 run robot_missions trip_report ~/my_drive
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_missions
python3 -m pytest -k trip_report
```

**Extra:** find and repair [bug 14](fix_the_bug.md).

## If it does not work

| You see | Do this |
|---|---|
| `Output folder 'my_drive' already exists` | Choose another name, for example `-o my_drive_2` |
| `... is not in this recording` | You recorded other topics. Compare with the command above |
| RViz shows nothing | Is **Fixed Frame** `odom`? Is `ros2 bag play` still running? |
| `TF_OLD_DATA ignoring data from the past` | You started the replay again. Click **Reset** at the bottom left. Is the simulation still running? Stop it |

Next: [see it, and drive there](17_see_and_drive.md).
