# 18. A robot that decides

A traffic light has three states: red, yellow, green. It is always in exactly **one** of them, and there are rules for the change. This idea is called a **state machine**, and
it makes difficult robots simple.

## First, a traffic light

Make a folder for small experiments, and a new file:

```bash
mkdir -p ~/play && cd ~/play
code traffic_light.py
```

Write it line by line:

```python
state = 'RED'
for second in range(4):
    print(state)
    if state == 'RED':
        state = 'GREEN'
    if state == 'GREEN':
        state = 'YELLOW'
    if state == 'YELLOW':
        state = 'RED'
```

```bash
python3 traffic_light.py
```

**You see** `RED` four times. There is no error message, but it is wrong! Take the first second: the state is `RED`, so the first rule makes it `GREEN`. Then the second rule looks,
finds `GREEN`, and makes it `YELLOW`. And the third rule makes it `RED` again. Three changes in one second.

**Repair it:** in the second and third rule, write `elif` instead of `if`. `elif` means: look here only if no rule before was right.

**You should see** `RED`, `GREEN`, `YELLOW`, `RED`.

## Two states

```bash
ros2 launch robot_navigation house.launch.py
```

```bash
ros2 run robot_missions wanderer
```

**You should see** the robot drive through the house, and turn when something is near. The terminal says every change:

```text
DRIVE -> TURN
TURN -> DRIVE
```

Open [wanderer.py](../robot_missions/robot_missions/wanderer.py), and find the function `next_state`. It is the whole decision:

```mermaid
stateDiagram-v2
    [*] --> DRIVE
    DRIVE --> TURN: something nearer than 0.8 m
    TURN --> DRIVE: free for more than 1.5 m
```

## Why two different limits?

The robot stops driving at 0.8 m. Why does it not drive again at 0.8 m, too?

Then this happens: at 0.79 m, it turns a little. Now it is 0.81 m, so it drives. After 1 cm, it is 0.80 m again, so it turns. The robot trembles.

With a second limit, there is a gap between "stop" and "go". This is called **hysteresis**. The heating in your home does the same: it starts at 19 degrees, and stops at 21.

**Try it:** change 1.5 to 0.8 in your copy, and watch the robot at a wall. Then change it back.

## Your turn: the night guard gets tired

Your patrol of [lesson 15](15_a_goal_from_your_program.md) walks from room to room. But a real robot has a battery. We pretend one: it loses 1 % every second, and at home it gets full again.

```bash
ros2 launch robot_navigation goal.launch.py
```

```bash
ros2 run robot_missions battery
```

It sends `/battery`, and its field `percentage` goes from 0 to 1. So 0.3 means 30 %.

Now write the guard, with three states:

| State | What it does | When it ends |
|---|---|---|
| `PATROL` | Drives to the next place | The battery is under 30 % |
| `GO_HOME` | Drives to (0, 0) | It is at home |
| `CHARGE` | Waits | The battery is over 95 % |

1. Copy your `patrol.py` to `robot_missions/robot_missions/night_guard.py`. Change the class name and the node name.
2. Write `next_state(state, battery, at_home)`. It returns the next state, or the same one. `at_home` is `True` or `False`.
3. Listen to `/battery` (`BatteryState` from `sensor_msgs.msg`), and remember the percentage.
4. At the end of every drive, first ask `next_state`, and then do what the state says.
5. While it charges, no drive ends. So you need a timer, too. It asks once a second, but only in the state `CHARGE`.

**Hints**

- Separate **deciding** and **doing**. `next_state` only decides. It sends nothing. That is why you can test it without a robot.
- Print every change, with the battery. When something goes wrong, these lines tell you why.
- At home means: the state was `GO_HOME`, and Nav2 said that it arrived. If Nav2 gave up, the robot is not at home.

### The math you need: is 30 % enough?

The longest drive of the patrol is about 7 m. The robot drives 0.4 m every second: 7 / 0.4 = 17.5 seconds. But it also has to turn, and it drives slowly in curves. We
measured 27 seconds. The battery loses 1 % every second, so one drive costs up to 27 %.

What if the battery is at 31 % at the end of a drive? The guard starts one more drive, and arrives with 4 %. Then it goes home, and that is another 27 %. The battery is empty on the
way! Try it, look at the numbers in your terminal, and choose a better limit. The test accepts every limit from 11 % to 80 %.

**Check it:**

```bash
ros2 run robot_missions night_guard
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_missions
python3 -m pytest -k night_guard
```

**One step further:** a fourth state, `EMPTY`. The robot stops, and asks for help.

**Extra:** find and repair [bug 16](fix_the_bug.md).

Bigger robots have hundreds of states. Then people use **behavior trees**. You already know a program that has one: `bt_navigator`. "BT" means behavior tree.

## If it does not work

| You see | Do this |
|---|---|
| `night_guard` never goes home | Does `battery` run? Look with `ros2 topic echo /battery --field percentage` |
| It goes home, and never comes back | The timer is missing: nobody asks while it charges |
| It drives, but not to a place | Is `wanderer` still running? Only one program may drive |

Next: [outdoors with GPS](19_outdoors_with_gps.md).
