# 20. CPU and GPU

Your robot will soon look at the world in 3D. Then millions of points wait for it, many times a second. Is the **CPU** fast enough, or do you need a **GPU**, the chip on a graphics card?
Here you look inside both, and then you measure it yourself.

**No NVIDIA card? No problem.** You can do everything here, and also the exercise. Only the GPU columns will be missing, so compare with mine.

## What is inside?

Every processor has the same three kinds of parts:

| Part | Its job | CPU | GPU |
|---|---|---|---|
| **Control** | Says what comes next | Large, one for each core | Small, one for a whole group of cores |
| **Cache** | Keeps things close, so that nobody has to wait | Large | Small |
| **Calculating** | Plus, minus, times | A few strong units | Thousands of simple ones |

Think of a kitchen. A CPU is like a few excellent cooks: each one can make any dish, and decide alone. A GPU is like thousands of helpers. Each group of helpers hears **one**
command, and all of them do it at the same moment: "Everybody, cut your carrot!"

The helpers win when there are many carrots, and the work is the same for each one. A single difficult dish is made faster by a cook.

And there is one more thing: the GPU has its own kitchen, far away. It has its own memory (**VRAM**). Everything has to travel there first, and the answer has to travel back. We call this **the trip**.

## Where a robot has carrots

| Work | Good for a GPU? |
|---|---|
| Move every point of a big 3D scan | Yes: the same calculation, for each point |
| Change every pixel of a picture | Yes |
| A neural network that finds people | Yes: millions of multiplications |
| A state machine, as in [lesson 18](18_a_robot_that_decides.md) | No: one small decision after the other |
| 360 points of a small lidar | No: the trip takes longer than the work |

## Prepare the GPU (only with an NVIDIA card)

```bash
nvidia-smi
```

**You should see** a table with the name of your card, and `CUDA` with a number. Is the command missing? Then you have no NVIDIA card, or no driver for it. Go to the next part.

[CuPy](https://cupy.dev) is like NumPy, but it calculates on the GPU. We put it into its own folder, so it does not disturb ROS 2. It needs about 2 GB.

```bash
sudo apt install python3-venv
python3 -m venv ~/gpu_env
~/gpu_env/bin/pip install "cupy-cuda13x[ctk]"
```

*Is your CUDA number smaller than 13, or is your card older than the GTX 16 and RTX 20 cards? Then write `cupy-cuda12x[ctk]` instead.*

## Measure it

First on the CPU. *Is there no folder `robot_vision` in your copy? Click **Actions > Get new lessons > Run workflow** on GitHub. Then `git pull`, and build.*

```bash
ros2 run robot_vision cpu_gpu
```

And with an NVIDIA card:

```bash
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_vision/robot_vision
~/gpu_env/bin/python cpu_gpu.py
```

The program makes up a cloud of points, like a big lidar. It turns and moves every point, and counts the ones nearer than 5 m. My laptop (Intel i9-14900HX and NVIDIA RTX 5070 Laptop) needs this many milliseconds:

| Points | 1 core | 32 cores | GPU, with the trip | GPU, without the trip |
|---|---|---|---|---|
| 1 000 | **0.01** | 1.3 | 0.16 | 0.13 |
| 10 000 | **0.03** | 1.3 | 0.17 | 0.13 |
| 100 000 | **0.23** | 6.6 | 0.30 | 0.13 |
| 1 000 000 | 3.6 | 9.6 | **2.4** | 0.15 |
| 10 000 000 | 104 | 54 | **26** | 4.2 |

Your numbers are different, and they change a little every time. But look at the pattern:

- **Few points:** one CPU core wins, and by far. It is done before the others have even started.
- **More cores are not always better.** Cutting the work into 32 pieces and collecting the answers takes time, too. Only the largest cloud is worth it.
- **Many points:** the GPU wins. But look at the last line: 26 ms, and only 4 of them are calculating. The rest is the trip!

### The math you need: how many times as fast?

Divide the **old** time by the **new** time:

```text
times as fast = CPU time / GPU time
```

| Points | Calculation | The GPU is |
|---|---|---|
| 100 000 | 0.23 / 0.30 = 0.77 | slower |
| 10 000 000 | 104 / 26 = 4 | 4 times as fast |
| 10 000 000, already there | 104 / 4.2 = 25 | 25 times as fast |

A number greater than 1 means: the GPU is faster. Smaller than 1 means: it is slower.

### The math you need: how heavy is a cloud?

One point has three numbers: x, y and z. Each number needs 4 bytes (`float32`). So a million points need 1 000 000 * 3 * 4 = 12 000 000 bytes, or 12 MB. They all have to make the trip.

## Three rules

1. **Small work stays on the CPU.** The trip is not worth it.
2. **Travel once, and do a lot there.** Ten steps on the GPU need only one trip. Ten trips with one step each are slow.
3. **Measure, don't guess.** And don't count the first run: the GPU has to wake up and prepare its program first.

## One program for both

Open [cpu_gpu.py](../robot_vision/robot_vision/cpu_gpu.py), and find the function `work`:

```python
def work(xp, cloud):
    x = COS * cloud[0] - SIN * cloud[1] + 2.0
    y = SIN * cloud[0] + COS * cloud[1] + 1.0
    distance = xp.sqrt(x * x + y * y + cloud[2] * cloud[2])
    return int((distance < 5.0).sum())
```

- There is **no loop**. `cloud[0]` is the whole row of all x. One line calculates with all points at once.
- `xp` is NumPy or CuPy. The same lines run on both.
- `cp.asarray(cloud)` sends the cloud to the GPU. `int(...)` brings the answer back.
- The GPU works in the background, while Python already goes on. `int(...)` waits for it. Without waiting, you would measure only how long it takes to *order* the work.

## Your turn: a safety box

Is something right in front of the robot? Look only at the points in a box:

| | From | To |
|---|---|---|
| x (forward) | 0 m | 3 m |
| y (left and right) | -0.5 m | 0.5 m |
| z (up) | 0.1 m: the floor does not count | 1.2 m: the robot fits under a higher thing |

1. Make a new file `safety_box.py` next to `cpu_gpu.py`.
2. Write `safety_box(cloud)`. The cloud has three rows: x, y and z.
3. It returns two things: how many points are in the box, and how near the nearest one is (the smallest x).
4. Is the box empty? Then return `0, None`.
5. In `main`, try it with `make_cloud(1_000_000)`.

**Hints**

- No loop! A loop over a million points takes very long. Write a **mask** instead: `x > 0` gives True or False for every point at once.
- Put masks together with `&`, and put each one in brackets: `(x > 0) & (x < 3)`. With `and`, you get an error: `The truth value of an array ... is ambiguous`.
- `mask.sum()` counts the True ones. `x[mask]` keeps only the x of these points.
- The smallest number of an empty list does not exist. So count first.

**Check it:**

```bash
ros2 run robot_vision safety_box
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_vision
python3 -m pytest -k safety_box
```

**One step further:** run your function on the GPU, too. Give it `cp.asarray(cloud)`, and it works without any change.

**Extra:** find and repair [bug 18](fix_the_bug.md).

## Does a robot need a GPU?

Everything a GPU calculates, a CPU can calculate as well. The question is how long it takes.

| | Examples |
|---|---|
| **Works well without** | All lessons until now: topics, 2D lidar, maps, Nav2, colors in a picture |
| **Works, but slower** | Gazebo with cameras, finding objects with a neural network, big point clouds |
| **Hardly possible without** | Training a big network, a 3D model of a room from hundreds of photos in a short time |
| **Does not start without** | Software that is made only for NVIDIA cards, for example the program of the ZED cameras |

## If it does not work

| You see | Do this |
|---|---|
| `No GPU found` | `ros2 run` uses the normal Python, which has no CuPy. Start it with `~/gpu_env/bin/python` |
| Still `No GPU found` | Does `nvidia-smi` work? After an update of the driver, restart the computer |
| `Failed to find CUDA headers` | Install CuPy with `[ctk]` at the end, and with the quotation marks |
| `Out of memory` | The cloud does not fit into the memory of your card. Take fewer points |
| The first run is very slow | That is normal. Only the next ones count |
| `The truth value of an array ... is ambiguous` | Write `&` instead of `and`, and brackets around each part |

Next: [from a picture to 3D](21_from_a_picture_to_3d.md).
