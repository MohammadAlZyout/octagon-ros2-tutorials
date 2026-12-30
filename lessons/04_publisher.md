# 4. Your first publisher

In lesson 2 you typed a message by hand. Now a program sends it, ten times a second.

## Build the code

You downloaded it in [lesson 3](03_vscode_and_github.md). Now ROS 2 must learn about it:

```bash
cd ~/ros2_ws && colcon build --symlink-install
```

**You should see** a `Summary` line without the word `failed`. Then open a new terminal, so it finds the packages. Always build in `~/ros2_ws`.

A **package** is a folder with your programs and two files about them: `package.xml` says what it needs, and `setup.py` lists its commands.

## Run it

Open the folder in VS Code (`code .`), and open two terminals there.

```bash
ros2 run turtlesim turtlesim_node        # terminal 1
ros2 run turtle_basics circle            # terminal 2
```

**You should see** the turtle drive a circle, again and again.

## Read it

Open [circle.py](../turtle_basics/turtle_basics/circle.py). Three lines do the work:

| Line | What it does |
|---|---|
| `self.create_publisher(Twist, '/turtle1/cmd_vel', 10)` | "I will send `Twist` messages to this topic" |
| `self.create_timer(0.1, self.on_timer)` | "Call `on_timer` every 0.1 seconds" |
| `self.publisher.publish(...)` | Send one message |

The size of the circle is speed divided by turning: 2.0 / 1.0 gives a radius of 2.

**Try it:** change `angular.z` to 2.0 and run it again. What is the radius now?

## Your turn: a figure eight

Write a program that drives one full circle to the left, then one to the right, and so on.

1. In the Explorer, copy `circle.py`, paste it in the same folder, and rename it to `figure_eight.py`. Change the class name and the node name.
2. Replace `circle_command()` with a function `command_at(seconds)`. It gets the seconds since the start and returns a `Twist`. Forward speed is
   always 2.0. Turning is 1.0 for the left circle and -1.0 for the right circle.
3. In the node, use the time since the start.
4. Build, open a new terminal, and run `ros2 run turtle_basics figure_eight`.

**Hints**

- At 1 radian per second, a full circle takes `2 * math.pi` seconds, about 6.28.
- `self.get_clock().now()` is the time now. Save it once at the start. The difference between two times has `.nanoseconds`.

## Check it and send it in

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials/turtle_basics
python3 -m pytest -k figure_eight        # your score
```

Then open Source Control in VS Code: write a message, **Commit**, and **Sync Changes** ([how](03_vscode_and_github.md#5-send-in-your-first-change)). Look at the
**Actions** tab on GitHub.

Next: [your first subscriber](05_subscriber.md).
