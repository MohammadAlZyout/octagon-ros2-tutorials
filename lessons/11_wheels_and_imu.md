# 11. Where am I? Wheels and IMU

Close your eyes, and walk ten steps through your room. Where are you now? You count your steps, and you feel how you turn. A robot does the same: it
counts how far its **wheels** turn, and an **IMU** feels how fast it turns.

## Install what part 3 needs

Once, for lessons 11 to 15:

```bash
sudo apt update
sudo apt install -y ros-jazzy-robot-localization ros-jazzy-slam-toolbox ros-jazzy-navigation2
cd ~/ros2_ws && colcon build --symlink-install
```

Then open a new terminal.

*Is there no folder `robot_navigation` in your copy? Bring the new lessons in: on the GitHub page of your copy, **Actions > Get new lessons > Run
workflow**. Then `git pull`, and build again.*

## A house with a wet floor

```bash
ros2 launch robot_navigation house.launch.py rviz:=position
```

**You should see** a house with three rooms in Gazebo, and the robot at x = 0, y = 0. The light blue patch in front of it is **water**. A wheel on it slips.
RViz looks from above. It is almost empty for now.

Open a second terminal, and compare three answers to the question "where is the robot?":

```bash
ros2 run robot_navigation compare_positions
```

| Answer | Color in RViz | Where it comes from |
|---|---|---|
| `wheels` | Red | Counting the turns of the wheels. This is called **odometry** |
| `filter` | Green | Wheels and IMU together |
| `truth` | White | Gazebo tells us. A real robot never has this line |

Now drive, in a third terminal:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

1. Press `z` a few times, until it says about `speed 0.3`.
2. Drive forward with `i`, until the robot stands **on the water**.
3. Turn right there with `l`, about a quarter of a turn. Drive on with `i`.
4. Turn left with `j`, and drive on.

**You should see** the red line leave the white one, while the green one stays close to it. At the end of each printed line you find both errors in
meters. In our test, the wheels were wrong by 0.85 m and by 29 degrees, and the filter by 0.26 m. Your numbers are different.

**Why?** The wheel on the water turned, but it did not push. The wheel counter cannot know that.

## What is an IMU?

IMU means *inertial measurement unit*. Your phone has one, too. The part that we use is the **gyroscope**: it says how fast something turns.

```bash
ros2 topic echo /imu --field angular_velocity.z
```

Turn the robot. Left is positive, right is negative, and the unit is radians per second. Stand still: the numbers are small, but not zero. Every real
sensor has such **noise**.

| | Good at | Bad at |
|---|---|---|
| Wheels | How far we drive | Turning, when a wheel slips |
| Gyroscope | How fast we turn | How far we drive: it does not know |

So take the best of both. This is called **sensor fusion**.

## The filter

The program `ekf_node` from the package `robot_localization` mixes the sensors. Its settings are in
[position.yaml](../robot_navigation/config/position.yaml). The important lines are two tables of `true` and `false`. They say what to take from each sensor:
the forward speed from the wheels, and the turning speed from the IMU.

EKF means *extended Kalman filter*. The idea is simple. Two friends guess how long a table is. One says 2.0 m, and is usually right. The other one says 2.4 m,
and is often wrong. You believe the first one more, and say 2.1 m. A Kalman filter does this many times a second: it **predicts** where the robot should be
now, looks at what the sensors say, and **corrects** itself. It believes a sensor more when its error is small.

The filter publishes the topic `/odometry/filtered` and the frame `odom` → `base_link`. In part 2, the wheels alone published this frame.

**Try it:** change the last `true` in `position.yaml`, the one of the IMU, to `false`. In the table of the wheels, change the `false` at the same place
(turning around z) to `true`. Start again, and drive over the water. Now the green line is as wrong as the red one. Change both back.

## If it does not work

| You see | Do this |
|---|---|
| `Package 'robot_navigation' not found` | Build again, and read the last lines: did every package finish? Then open a new terminal |
| The build stops with `can't copy ...: doesn't exist` | You deleted or renamed a file that was built before. In the **Files** app, delete the folder of that package in `ros2_ws/build`, and build again |
| `package 'robot_localization' not found` | Do the install step at the top of this page |
| Two Gazebo windows, or the robot does not start at x = 0 | An old simulation still runs. Closing the terminal window does not stop it. Run `pkill -f 'gz sim'`, and start again. Next time, stop with **Ctrl+C** |
| `Waiting for /odom, ...` and nothing else | The simulation is not running, or it is paused. Press play in Gazebo |
| The green line is missing | Start `compare_positions`, and drive a little |

**Next:** how do you get from two wheels to a place? [Lesson 12, your own odometry](12_your_own_odometry.md).
