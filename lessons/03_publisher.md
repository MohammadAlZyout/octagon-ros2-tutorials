# 3. Your first publisher

In lesson 2 you typed a message by hand. Now a program sends it, ten times a second.

## Get the code

First make your own copy with **Use this template** ([how](../README.md#get-your-score-automatically)). Name it `octagon-ros2-tutorials`. Then, with
your GitHub name:

```bash
sudo apt install -y gh && gh auth login      # first time only: GitHub.com, HTTPS, Yes, web browser
cd ~/ros2_ws/src
gh repo clone <your-name>/octagon-ros2-tutorials
cd ~/ros2_ws && colcon build --symlink-install
```

**You should see** `Summary: 1 package finished`, or more if you have other packages. Open a new terminal, so it finds the package.

A **package** is a folder with your programs and two files about them: `package.xml` says what it needs, and `setup.py` lists its commands.

## Run it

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

1. Copy `circle.py` to `figure_eight.py`, in the same folder. Change the class name and the node name.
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
git add . && git commit -m "Add figure eight" && git push
```

If Git asks who you are, follow the two commands it prints. Then look at the **Actions** tab on GitHub.

Next: [your first subscriber](04_subscriber.md).
