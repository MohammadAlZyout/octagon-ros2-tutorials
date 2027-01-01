# Fix the bug

Nineteen small programs, numbered from 4 to 22. The number is only a name: the table says which lesson helps. Each has **one** mistake that every beginner makes. Repairing a program teaches at least
as much as writing one.

**How it works**

1. Build once: `cd ~/ros2_ws && colcon build --symlink-install`. Then open a new terminal.
2. Run the program and look at what happens. Say what is wrong **before** you open the file.
3. Repair it in `fix_the_bug/fix_the_bug/`. One or two changed words are enough.
4. Check it, then commit and sync:

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials/fix_the_bug
python3 -m pytest
```

| Bug | Run this first | What goes wrong | Where to look |
|---|---|---|---|
| `bug_4` | | `ros2 run fix_the_bug bug_4` says `No executable found` | [Lesson 4](04_publisher.md): where does a package list its commands? |
| `bug_5` | turtlesim | It never prints anything. There is no error either | [Lesson 5](05_subscriber.md): compare with `ros2 topic list` |
| `bug_6` | turtlesim | `ros2 param set /bug_6 speed 1.5` fails | [Lesson 6](06_services_parameters_launch.md): read the error message aloud |
| `bug_7` | the simulation | The robot jerks: it turns, stops, turns, stops | [Lesson 7](07_robot_in_simulation.md): what does the watchdog do? |
| `bug_8` | the simulation | It says 2.7 m, but straight ahead the way is free for 3.4 m | [Lesson 8](08_lidar.md): degrees or radians? |
| `bug_9` | the simulation | It crashes with `IndexError` | [Lesson 9](09_camera.md): which number comes first in a table? |
| `bug_10` | the simulation | It says x = 3.1, but the box is at 3.7 | [Lesson 10](10_model_and_frames.md): on which side of `base_link` is the lidar? |
| `bug_11` | the house | Turn once around: it says thousands of degrees | [Lesson 12](12_your_own_odometry.md): speed is not an angle yet. What is missing? |
| `bug_12` | the goal | It says that nothing is known at the start of the robot | [Lesson 13](13_making_a_map.md): where is the corner of the map? |
| `bug_13` | the goal | Start it twice: the second time, it drives 2 m farther | [Lesson 15](15_a_goal_from_your_program.md): x = 2, measured from where? |
| `bug_14` | a recording of lesson 16 | It says many times too much | [Lesson 16](16_record_and_replay.md): a step goes from the last place to the next one |
| `bug_15` | | The place is behind the box | [Lesson 17](17_see_and_drive.md): draw the robot, the box and the place on paper |
| `bug_16` | the house | At a wall, the robot trembles | [Lesson 18](18_a_robot_that_decides.md): compare the two limits |
| `bug_17` | | It wants to turn by 340 degrees | [Lesson 19](19_outdoors_with_gps.md): is there a shorter way around? |
| `bug_18` | | The GPU needs less time, but is called slower | [Lesson 20](20_cpu_and_gpu.md): which time comes first? |
| `bug_19` | | The floor is above the camera, and the lamp below it | [Lesson 21](21_from_a_picture_to_3d.md): where is row 0? |
| `bug_20` | | The box is 272 m away, in a room of 8 m | [Lesson 22](22_two_eyes.md): which unit has each number? |
| `bug_21` | | It keeps the grass, and throws the nose away | [Lesson 23](23_photos_to_3d.md): which pairs are sure? |
| `bug_22` | | The more it learns, the worse it gets | [Lesson 24](24_nerf.md): which way is downhill? |

"The simulation" is `ros2 launch octagon_sim sim.launch.py`. "The house" is
`ros2 launch robot_navigation house.launch.py`, and "the goal" is `ros2 launch robot_navigation goal.launch.py`.

*Does a new bug say `No executable found`? Your copy is older than this bug. Add its line to `fix_the_bug/setup.py` yourself, as you did for bug 4, and build.*
