# ROS 2 from scratch

Learn ROS 2 step by step, first with a turtle on your screen and later with a simulated robot called Octagon. You don't need a robot or any
ROS experience.

**You need:** a computer that can run Ubuntu 24.04, and basic math (angles, x and y). New to Python? There is a [short lesson](lessons/python_basics.md) for it.

## Lessons

**Part 1: the basics, with a turtle**

| Lesson | You learn | Exercise |
|---|---|---|
| [0. What we will build](lessons/00_what_we_build.md) | What ROS 2 is for | |
| [1. Install Ubuntu and ROS 2](lessons/01_setup.md) | From Windows to "Hello World" | |
| [2. Nodes and topics](lessons/02_nodes_and_topics.md) | How programs talk to each other | |
| [3. VS Code and GitHub](lessons/03_vscode_and_github.md) | Your editor, and how to send in your work | |
| [Python for robots](lessons/python_basics.md) | The Python you need. Skip it if you know lists, functions and classes | `python_basics`: four programs and four bugs |
| [4. Your first publisher](lessons/04_publisher.md) | Make the turtle drive a circle | `figure_eight.py` |
| [5. Your first subscriber](lessons/05_subscriber.md) | React to where the turtle is | `distance_meter.py` |
| [6. Services, parameters, launch files](lessons/06_services_parameters_launch.md) | Start and change everything with one command | `small_circle.launch.py` |

**Part 2: a robot and its sensors**

| Lesson | You learn | Exercise |
|---|---|---|
| [7. A robot in simulation](lessons/07_robot_in_simulation.md) | Drive a robot in Gazebo | `square.py` |
| [8. Lidar](lessons/08_lidar.md) | Measure distances all around | `stop_before_wall.py` |
| [9. Camera](lessons/09_camera.md) | Colors, distances and 3D points | `find_orange.py` |
| [10. The robot model and frames](lessons/10_model_and_frames.md) | Where every measurement belongs | `obstacle_position.py` |
| [Line by line](lessons/line_by_line.md) | Write a node from an empty file, and understand every library so far | `my_node.py`, `follow_me.py` |

**Part 3: position, maps and goals**

| Lesson | You learn | Exercise |
|---|---|---|
| [11. Where am I? Wheels and IMU](lessons/11_wheels_and_imu.md) | Why wheels alone are wrong, and how to mix sensors | `my_odometry.py` |
| [12. Making a map](lessons/12_making_a_map.md) | Draw the house with the lidar | `map_reader.py` |
| [13. Going to a goal](lessons/13_going_to_a_goal.md) | The robot finds its own way | `patrol.py` |

**Extra: [fix the bug](lessons/fix_the_bug.md).** One small broken program for each lesson from 4 to 13. Can you repair them all?

## How to use a lesson page

1. Open the lesson in the table above, and work from top to bottom.
2. Every gray box is a command. Point at it, click the **copy** button at its right side, and paste it into the terminal with **Ctrl+Shift+V**. Then press Enter.
3. Compare with **You should see**. Is it different? Look for **If it does not work** on the same page, or ask in the
   [Discussions](https://github.com/MohammadAlZyout/octagon-ros2-tutorials/discussions).
4. Do the part **Your turn** yourself, and check it with the command below it.

## Get your score automatically

1. New to GitHub? [Make a free account](lessons/github_account.md) first.
2. Make your own copy with **Use this template > Create a new repository**, and keep it **Public**. [Lesson 3](lessons/03_vscode_and_github.md) shows every step.
3. Do an exercise, commit it, and push it to your copy.
4. Open the **Actions** tab of your copy and click the newest run. After a few minutes you see, for example, `figure_eight: 6/8`.

The same page has a link to share your progress on LinkedIn or Facebook, in English or Arabic, and a badge with your progress. Copy its line into any page of yours on GitHub.

There are no deadlines: start any time, and try as often as you like. New lessons come into your copy with **Actions > Get new lessons > Run workflow**.

The same check runs on your computer, in the folder `python_basics`, `turtle_basics`, `robot_basics` or `robot_navigation`:

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials/turtle_basics
python3 -m pytest
```

## License

Copyright 2026 Mohammad S. Alzyout. Licensed under the [Apache License 2.0](LICENSE): you may use, change and share this code, if you keep the
copyright and license notices.
