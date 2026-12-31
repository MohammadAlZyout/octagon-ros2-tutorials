# Line by line: write a node yourself

So far you read programs, copied them, and changed them. Now you write one, from an empty file. We add a few lines, run them, and look at what changed. Then
come the next lines.

**How to use this page:** type every line yourself, don't copy it. After each step, run the program. Take your time: write, run, look, and only then go on.

In the code below, a green line with `+` is new, and a red line with `-` goes away. Don't type the `+`. Lost? The program after every step is in
[line_by_line/steps](../line_by_line/steps).

*Is there no folder `line_by_line` in your copy? On the GitHub page of your copy, click **Actions > Get new lessons > Run workflow**. Then `git pull`.*

## Part 1: from an empty file to a node

In VS Code, make a new file `my_node.py` in the folder `line_by_line`. Open a terminal:

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials/line_by_line
```

Run it after each step with:

```bash
python3 my_node.py
```

This is plain Python: no package, no `setup.py`, no build. Perfect for trying things.

### Step 1: get ROS 2, and switch it on

```python
import rclpy

rclpy.init()
```

| Line | What it does |
|---|---|
| `import rclpy` | A **library** is code that somebody already wrote. `import` brings it into your program. `rclpy` means *ROS client library for Python*: with it, Python can speak ROS 2 |
| `rclpy.init()` | Switches ROS 2 on. The dot means: the `init` that belongs to `rclpy` |

**You should see** nothing at all. That is good: no error.

**Make a mistake:** write `import rclpi`. You see `ModuleNotFoundError: No module named 'rclpi'`. Python looked for this library and did not find it. The same
message with the right name, `rclpy`, means that this terminal does not know ROS 2: open a new one. Now repair it.

### Step 2: a node

```diff
  import rclpy
+ from rclpy.node import Node

  rclpy.init()
+ node = Node('my_node')
```

| Line | What it does |
|---|---|
| `from rclpy.node import Node` | Takes one thing, `Node`, out of the part `rclpy.node`. Now you can write `Node`, and not `rclpy.node.Node` |
| `node = Node('my_node')` | Builds a node, and keeps it under the name `node`. `'my_node'` is its name in ROS 2: that is what the others see |

**Make a mistake:** put a `#` before `rclpy.init()`. You see `NotInitializedException: rclpy.init() has not been called`. The order matters: first switch on, then build.

### Step 3: say something

```diff
  import rclpy
  from rclpy.node import Node

  rclpy.init()
  node = Node('my_node')
+ node.get_logger().info('Hello!')
```

Every node has a logger. `info` is a normal message, and there are also `warning` and `error`.

**You should see** `[INFO] [1798746174.7] [my_node]: Hello!`: the kind, the time in seconds since 1970, who says it, and the text. `print` would give only the text.

### Step 4: stay alive

After its last line, a program ends. A robot program must go on.

```diff
  import rclpy
  from rclpy.node import Node

  rclpy.init()
  node = Node('my_node')
  node.get_logger().info('Hello!')
+ rclpy.spin(node)
```

`spin` means: stay here, wait, and call my functions when something happens.

**You should see** `Hello!`, and the program does not end. In a second terminal, `ros2 node list` shows `/my_node`. Stop it with Ctrl+C. A long text appears, and
it ends with `KeyboardInterrupt`. That is only your Ctrl+C. In step 7, we make this nicer.

### Step 5: again and again

```diff
  import rclpy
  from rclpy.node import Node

+
+ def on_timer():
+     node.get_logger().info('Hello!')
+
+
  rclpy.init()
  node = Node('my_node')
- node.get_logger().info('Hello!')
+ node.create_timer(1.0, on_timer)
  rclpy.spin(node)
```

| Line | What it does |
|---|---|
| `def on_timer():` | A function: a recipe with a name. Nothing happens until somebody calls it |
| `node.create_timer(1.0, on_timer)` | An alarm clock: call `on_timer` every 1.0 seconds |

**You should see** a new `Hello!` every second.

**Change it:** what happens with `0.1`? And with `5.0`? Guess first, then run it.

**Make a mistake:** write `on_timer()` with parentheses. You see `Hello!` once, and then `TypeError: 'NoneType' object is not callable`. With parentheses, you **call** the
function now, and give the timer only its answer, which is nothing. Without them, you give the timer the function itself. A function that somebody else
calls for you is a **callback**.

## Part 2: a node with a memory

### Step 6: count, with a class

The node should count: 1, 2, 3. So we try this:

```python
count = 0

def on_timer():
    count = count + 1
    node.get_logger().info(f'Count: {count}')
```

It stops with `UnboundLocalError: cannot access local variable 'count' where it is not associated with a value`. A variable inside a function belongs to this function, and it is
forgotten at the end. We need a place that stays: a **class**. It keeps values and functions together.

```python
import rclpy
from rclpy.node import Node


class MyNode(Node):

    def __init__(self):
        super().__init__('my_node')
        self.count = 0
        self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        self.count = self.count + 1
        self.get_logger().info(f'Count: {self.count}')


rclpy.init()
rclpy.spin(MyNode())
```

| Line | What it does |
|---|---|
| `class MyNode(Node):` | A new kind of node. It gets everything that `Node` can do, and we add more. This is called *inheritance* |
| `def __init__(self):` | Runs once, when the node is built. Everything that must be ready goes here |
| `super().__init__('my_node')` | Lets `Node` do its own preparation first, and gives it the name |
| `self.count = 0` | `self` is this node. `self.count` is its own number, and it stays |
| `self.create_timer(1.0, self.on_timer)` | As before. But now the function belongs to the node, so: `self.on_timer` |
| `self.count = self.count + 1` | First the right side: take the old number, add 1. Then store it under the same name |
| `f'Count: {self.count}'` | An *f-string*: it puts the value into the text |
| `rclpy.spin(MyNode())` | Builds the node, and keeps it running |

**You should see** `Count: 1`, `Count: 2`, `Count: 3`.

**Make two mistakes,** one after the other:

- Leave out the line with `super()`. You see `AttributeError: 'MyNode' object has no attribute '_default_callback_group'`. The node was never prepared, so its parts are missing.
- Write `def on_timer():` without `self`. You see `takes 0 positional arguments but 1 was given`. Python always hands over the node itself. `self` is the place where it arrives.

### Step 7: a clean start and a clean end

```diff
  import rclpy
  from rclpy.node import Node


  class MyNode(Node):

      def __init__(self):
          super().__init__('my_node')
          self.count = 0
          self.create_timer(1.0, self.on_timer)

      def on_timer(self):
          self.count = self.count + 1
          self.get_logger().info(f'Count: {self.count}')


+ def main():
- rclpy.init()
+     rclpy.init()
+     try:
- rclpy.spin(MyNode())
+         rclpy.spin(MyNode())
+     except KeyboardInterrupt:
+         pass
+
+
+ if __name__ == '__main__':
+     main()
```

| Line | What it does |
|---|---|
| `def main():` | One function that starts everything. `ros2 run` needs it: in `setup.py` you wrote `my_package.counter:main` |
| `try:` and `except KeyboardInterrupt:` | Try this. If Ctrl+C comes, don't complain |
| `pass` | Do nothing. Python wants at least one line here |
| `if __name__ == '__main__':` | True only when you start this file yourself. When another program imports it, `main()` does not run |

**You should see** the same as before, but Ctrl+C ends it quietly.

### Step 8: tell the others

```diff
  import rclpy
  from rclpy.node import Node
+ from std_msgs.msg import Int32


  class MyNode(Node):

      def __init__(self):
          super().__init__('my_node')
          self.count = 0
+         self.publisher = self.create_publisher(Int32, '/count', 10)
          self.create_timer(1.0, self.on_timer)

      def on_timer(self):
          self.count = self.count + 1
          self.get_logger().info(f'Count: {self.count}')
+         message = Int32()
+         message.data = self.count
+         self.publisher.publish(message)


  def main():
      rclpy.init()
      try:
          rclpy.spin(MyNode())
      except KeyboardInterrupt:
          pass


  if __name__ == '__main__':
      main()
```

| Line | What it does |
|---|---|
| `from std_msgs.msg import Int32` | The kind of message: one whole number. `std_msgs` has the simple ones |
| `self.create_publisher(Int32, '/count', 10)` | What we send, on which topic, and how many messages may wait when somebody is slow |
| `message = Int32()` | An empty form |
| `message.data = self.count` | Fill it in. `ros2 interface show std_msgs/msg/Int32` tells you that its field is called `data` |
| `self.publisher.publish(message)` | Send it |

**You should see** the numbers in a second terminal: `ros2 topic echo /count`.

**Your score:** `python3 -m pytest -k my_node`

**Your turn, without help:** count down from 10, and say `Start!` at 0. Then: a second node that listens to `/count`, and prints only the even numbers.

## Part 3: a robot that follows you

Now something bigger, in the same way. The robot keeps 1 m distance to whatever is in front of it. Cars do the same on the highway: it is called
**adaptive cruise control**.

Before you write, answer three questions. They work for every node:

| Question | Here |
|---|---|
| What does it need to know? | The distance in front: `/lidar/scan` |
| What does it decide? | Its speed |
| What does it send? | `/cmd_vel` |

Start the simulation in one terminal, and make a new file `follow_me.py` in the folder `line_by_line`:

```bash
ros2 launch octagon_sim sim.launch.py
```

### Step 1: does something arrive?

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


class FollowMe(Node):

    def __init__(self):
        super().__init__('follow_me')
        self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

    def on_scan(self, scan):
        self.get_logger().info(f'I got {len(scan.ranges)} distances')


def main():
    rclpy.init()
    try:
        rclpy.spin(FollowMe())
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
```

You know every line of this frame. New is only this: `create_subscription` calls `on_scan` for each new message, and hands it over as `scan`. We need no timer: the lidar is our clock.

**You should see** `I got 541 distances`, about 10 times a second. Always do this first: if nothing arrives, the rest cannot work.

### Step 2: one distance

```diff
  import rclpy
  from rclpy.node import Node
  from sensor_msgs.msg import LaserScan


  class FollowMe(Node):

      def __init__(self):
          super().__init__('follow_me')
          self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

      def on_scan(self, scan):
-         self.get_logger().info(f'I got {len(scan.ranges)} distances')
+         middle = len(scan.ranges) // 2
+         distance = scan.ranges[middle]
+         self.get_logger().info(f'{distance:.2f} m')


  def main():
      rclpy.init()
      try:
          rclpy.spin(FollowMe())
      except KeyboardInterrupt:
          pass


  if __name__ == '__main__':
      main()
```

The list has 541 distances, from right to left. The one in the middle looks straight ahead. `//` divides and keeps only the whole number: 541 // 2 is 270. The first place in
a list is 0, so number 270 is exactly the middle. `:.2f` means: two digits after the point.

**You should see** about `3.40 m`. That is the orange box.

### Step 3: use your own code again

One ray is not enough: it misses a thin table leg. In [lesson 8](08_lidar.md), we already wrote a function that finds the nearest thing in front. So import it! A library can also be your own.

```diff
  import rclpy
  from rclpy.node import Node
+ from robot_basics.nearest_obstacle import nearest_ahead
  from sensor_msgs.msg import LaserScan


  class FollowMe(Node):

      def __init__(self):
          super().__init__('follow_me')
          self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

      def on_scan(self, scan):
+         distance = nearest_ahead(scan.ranges, scan.angle_min, scan.angle_increment)
-         middle = len(scan.ranges) // 2
-         distance = scan.ranges[middle]
-         self.get_logger().info(f'{distance:.2f} m')
+         self.get_logger().info(f'{distance} m')


  def main():
      rclpy.init()
      try:
          rclpy.spin(FollowMe())
      except KeyboardInterrupt:
          pass


  if __name__ == '__main__':
      main()
```

### Step 4: decide

How fast? We want to stand still at 1 m. Further away means forward, and closer means back. So take the difference, and make it a speed:

```text
speed = 0.5 * (distance - 1.0)

3.0 m:  0.5 * (3.0 - 1.0) =  1.0     forward
1.0 m:  0.5 * (1.0 - 1.0) =  0       stay
0.6 m:  0.5 * (0.6 - 1.0) = -0.2     back
```

The bigger the error, the stronger the answer. This is a **proportional controller**. The 0.5 is the **gain**: how strongly it reacts.

```diff
  import rclpy
  from rclpy.node import Node
  from robot_basics.nearest_obstacle import nearest_ahead
  from sensor_msgs.msg import LaserScan
+
+
+ def speed_for(distance):
+     return 0.5 * (distance - 1.0)


  class FollowMe(Node):

      def __init__(self):
          super().__init__('follow_me')
          self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

      def on_scan(self, scan):
          distance = nearest_ahead(scan.ranges, scan.angle_min, scan.angle_increment)
-         self.get_logger().info(f'{distance} m')
+         self.get_logger().info(f'{distance:.2f} m, speed {speed_for(distance):.2f}')


  def main():
      rclpy.init()
      try:
          rclpy.spin(FollowMe())
      except KeyboardInterrupt:
          pass


  if __name__ == '__main__':
      main()
```

The robot does not move yet. We only print. First look whether the numbers make sense, and only then let a robot drive.

### Step 5: what can go wrong?

- 1.0 m/s is too fast for us. `min(0.3, speed)` takes the smaller one, so it is never more than 0.3. `max(-0.3, ...)` does the same for driving back.
- If nothing is in front, `nearest_ahead` gives `None`. Then step 4 stops with a `TypeError`, because nobody can calculate `None - 1.0`.

```diff
  import rclpy
  from rclpy.node import Node
  from robot_basics.nearest_obstacle import nearest_ahead
  from sensor_msgs.msg import LaserScan


  def speed_for(distance):
+     if distance is None:
+         return 0.0
-     return 0.5 * (distance - 1.0)
+     speed = 0.5 * (distance - 1.0)
+     return max(-0.3, min(0.3, speed))


  class FollowMe(Node):

      def __init__(self):
          super().__init__('follow_me')
          self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

      def on_scan(self, scan):
          distance = nearest_ahead(scan.ranges, scan.angle_min, scan.angle_increment)
-         self.get_logger().info(f'{distance:.2f} m, speed {speed_for(distance):.2f}')
+         self.get_logger().info(f'{distance} m, speed {speed_for(distance):.2f}')


  def main():
      rclpy.init()
      try:
          rclpy.spin(FollowMe())
      except KeyboardInterrupt:
          pass


  if __name__ == '__main__':
      main()
```

### Step 6: drive

```diff
  import rclpy
+ from geometry_msgs.msg import Twist
  from rclpy.node import Node
  from robot_basics.nearest_obstacle import nearest_ahead
  from sensor_msgs.msg import LaserScan


  def speed_for(distance):
      if distance is None:
          return 0.0
      speed = 0.5 * (distance - 1.0)
      return max(-0.3, min(0.3, speed))


  class FollowMe(Node):

      def __init__(self):
          super().__init__('follow_me')
+         self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
          self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

      def on_scan(self, scan):
          distance = nearest_ahead(scan.ranges, scan.angle_min, scan.angle_increment)
-         self.get_logger().info(f'{distance} m, speed {speed_for(distance):.2f}')
+         command = Twist()
+         command.linear.x = speed_for(distance)
+         self.publisher.publish(command)


  def main():
      rclpy.init()
      try:
          rclpy.spin(FollowMe())
      except KeyboardInterrupt:
          pass


  if __name__ == '__main__':
      main()
```

`Twist` is the message for movement. `linear.x` is forward, in meters per second. Everything that we don't fill in stays 0.

**You should see** the robot drive to the orange box, and stop about 1 m before it.

Now move the box. In a third terminal, send this command to Gazebo:

```bash
gz service -s /world/room/set_pose --reqtype gz.msgs.Pose --reptype gz.msgs.Boolean --timeout 2000 --req 'name: "orange_box", position: {x: 4.8, z: 0.5}'
```

It says `data: true`, the box is 0.8 m further away, and the robot follows. With `x: 4.0`, the box is back in its old place.

It looks only to the front. Never drive a real robot backward like this.

### Step 7: a setting

```diff
  import rclpy
  from geometry_msgs.msg import Twist
  from rclpy.node import Node
  from robot_basics.nearest_obstacle import nearest_ahead
  from sensor_msgs.msg import LaserScan


- def speed_for(distance):
+ def speed_for(distance, gap=1.0):
      if distance is None:
          return 0.0
-     speed = 0.5 * (distance - 1.0)
+     speed = 0.5 * (distance - gap)
      return max(-0.3, min(0.3, speed))


  class FollowMe(Node):

      def __init__(self):
          super().__init__('follow_me')
+         self.declare_parameter('gap', 1.0)
          self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
          self.create_subscription(LaserScan, '/lidar/scan', self.on_scan, 10)

      def on_scan(self, scan):
          distance = nearest_ahead(scan.ranges, scan.angle_min, scan.angle_increment)
+         gap = self.get_parameter('gap').value
          command = Twist()
-         command.linear.x = speed_for(distance)
+         command.linear.x = speed_for(distance, gap)
          self.publisher.publish(command)


  def main():
      rclpy.init()
      try:
          rclpy.spin(FollowMe())
      except KeyboardInterrupt:
          pass


  if __name__ == '__main__':
      main()
```

`gap=1.0` in the function is a **default**: if you don't give a value, it is 1.0. The parameter makes it a setting that you can change while the robot drives:

```bash
ros2 param set /follow_me gap 2.0
```

**You should see** the robot drive back.

**Your score:** `python3 -m pytest -k follow_me`

**Your turn, without help:** what happens with a gain of 3.0, and with 0.05? Then make the robot also turn toward the nearest thing.

## Part 4: every library so far

### Three ways to import

| You write | You use it like this |
|---|---|
| `import math` | `math.sqrt(9)` |
| `import numpy as np` | `np.array([1, 2])`: a short name for a long one |
| `from math import sqrt` | `sqrt(9)` |

`from math import *` takes everything. Don't: nobody can see anymore where a name comes from.

### What we used, and why

| Library | What it is for | First used |
|---|---|---|
| `rclpy` | Switch ROS 2 on, and keep a node running | [Lesson 4](04_publisher.md) |
| `rclpy.node`: `Node` | Everything that a node can do | Lesson 4 |
| `rclpy.executors`: `ExternalShutdownException` | Comes when somebody else stops ROS 2, and not your Ctrl+C. Our examples catch both | Lesson 4 |
| `rclpy.parameter`: `Parameter` | Give a node a setting at the start, for example `use_sim_time` | [Lesson 7](07_robot_in_simulation.md) |
| `rclpy.time`: `Time` | A moment. `Time()` in a frame question means: the newest | [Lesson 10](10_model_and_frames.md) |
| `geometry_msgs.msg`: `Twist` | A movement: forward speed and turning speed | Lesson 4 |
| `turtlesim.msg`: `Pose` | Where the turtle is | [Lesson 5](05_subscriber.md) |
| `sensor_msgs.msg`: `LaserScan`, `Image` | What a lidar and a camera send | Lessons 8 and 9 |
| `std_msgs.msg`: `Int32` | Simple values: a number, a text, yes or no | This page |
| `math` | Sine, cosine, square root, pi. Comes with Python | Lesson 4 |
| `numpy` | Calculates with whole tables at once. An image is a table | [Lesson 9](09_camera.md) |
| `tf2_ros`: `Buffer`, `TransformListener` | Remembers all frames, and answers: where is this, seen from there? | Lesson 10 |
| `launch`, `launch_ros` | Start many programs with one file | [Lesson 6](06_services_parameters_launch.md) |
| `ament_index_python` | Finds the folder of an installed package | Lesson 7 |
| `os`, `glob` | Files and folders | Launch files and `setup.py` |
| `setuptools` | Installs your package, in `setup.py` | Lesson 4 |
| `pytest` | Checks programs. It gives you your score | [Lesson 3](03_vscode_and_github.md) |

An import works on your computer, but not on the one of your friend? Then the library is not installed there. That is why `package.xml` lists everything that a package needs.

### Lines that look difficult

| Line | In plain words |
|---|---|
| `for i, distance in enumerate(ranges):` | Go through the list, and also count: 0, 1, 2 |
| `angle = angle_min + i * angle_increment` | The first angle, plus as many small steps as we have done |
| `math.isfinite(distance)` | Is it a real number? A lidar says `inf` when it sees nothing |
| `return min(found) if found else None` | The smallest one. But if the list is empty: nothing |
| `np.frombuffer(msg.data, np.uint8)` | The image arrives as one long row of bytes. Read each byte as a number from 0 to 255 |
| `.reshape(msg.height, msg.width, 3)` | Fold this row into a table: rows, columns, and three colors |
| `if self.color is None: return` | No image yet? Then stop here, and try again next time |
| `(now - self.start).nanoseconds / 1e9` | The time since the start, in seconds. `1e9` is a one with nine zeros |
| `self.buffer.lookup_transform('odom', 'base_link', Time())` | Where is the robot, seen from its start? |
| `red, green, blue = self.color` | Three values into three names, in one line |

### Find out yourself

```bash
ros2 interface show sensor_msgs/msg/LaserScan        # what is in this message?
python3 -c "import math; help(math.hypot)"           # what does this function do?
```

In VS Code, hold the mouse over a name to read about it. Ctrl and a click opens the place where it was written.

## If it does not work

| You see | Do this |
|---|---|
| `ModuleNotFoundError: No module named 'robot_basics'` | Build once: `cd ~/ros2_ws && colcon build --symlink-install`. Then open a new terminal |
| `IndentationError` | The spaces at the start of a line are part of the program. Use four for each level |
| `can't open file 'my_node.py'` | Your terminal is in another folder. Do the `cd` of part 1 |
| `follow_me` runs, but prints nothing | Is the simulation running? `ros2 topic hz /lidar/scan` should say about 10 |

**Next:** in part 3, the robot finds out where it is: [lesson 11](11_wheels_and_imu.md).
