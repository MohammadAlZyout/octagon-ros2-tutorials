# 24. A neural network learns the stone head

In [lesson 23](23_photos_to_3d.md), we took 53 photos and built a cloud of points. Today we use the same photos, but we build **no points at all**. A small neural network learns the garden by heart. Then you ask it: what would I see
from *here*? And it paints a picture, from a place where no camera ever was.

Books call this **NeRF**: *Neural Radiance Field*. You need no graphics card, and we write everything ourselves, with NumPy.

## Look at it first

*Is there no file `nerf.py` in your copy? Click **Actions > Get new lessons > Run workflow** on GitHub. Then `git pull`, and build.*

First, one small package. It makes the same NumPy about ten times faster, because it uses all the tricks of your CPU:

```bash
sudo apt install libopenblas0
```

Then let it learn:

```bash
ros2 run robot_vision nerf
```

**You should see** a new line every few seconds:

```text
Working on the CPU
Step     1: the secret photo is wrong by 26.1 %, 1 s
Step   100: the secret photo is wrong by  9.5 %, 6 s
Step   500: the secret photo is wrong by  3.8 %, 26 s
```

While it learns, open the folder `nerf` in your home folder. There is a new picture every 100 steps. On the left is what the network paints. On the right is the real photo. The network **never saw this photo**: we kept it secret, for the exam.

After a few minutes, there is also a short film, `flight.mp4`: a flight around the head.

## What is a neural network?

A machine with many small knobs. Numbers go in, numbers come out. The knobs are called **weights**.

Let's take the smallest one in the world, with one knob. One pen costs 2 dollars, but the machine doesn't know that. Make a file `tiny_learn.py` in the folder `~/play`, and run it after every step.

```python
price = 0.5
guess = price * 3
print(guess)
```

Three pens, and it guesses 1.5 dollars. The receipt says 6. So the error is:

```python
error = guess - 6
print(error)
```

**You should see** `-4.5`. Too low! So the knob must go up. But how much? Imagine you stand on a hill in the fog, and you want to go down. You feel with your foot where it goes down, and take a small step. Then again.

```python
for step in range(10):
    error = price * 3 - 6
    slope = 2 * error * 3
    price = price - 0.02 * slope
    print(round(price, 2))
```

**You should see** `1.04`, `1.39`, `1.61` ... and at the end `1.98`. Nobody told it the rule. It learned from the mistakes!

- The thing we want to make small is `error * error`. So too high and too low are both bad.
- `slope` tells how fast it changes when we turn the knob: this is the derivative, `2 * error * 3`.
- The **minus** means: downhill.
- `0.02` is the size of the step. Try `0.2`. What happens?

Our real network has about 12 000 knobs instead of one. But it learns in exactly this way: guess, compare, turn every knob a little downhill.

## Step 1: learn one photo

Before 3D, something easier. Two numbers go in: how far to the right, and how far down. Three numbers come out: red, green and blue.

```bash
ros2 run robot_vision learn_picture 0
```

**You should see** a picture in the folder `nerf`: first the photo, then what the network knows after 50, 300 and 1500 steps. It is only fog! The network finds it hard to change its answer quickly from one pixel to the next.

The trick: don't give it only the place. Give it also some **waves**, slow ones and fast ones: `sin(x)`, `sin(2x)`, `sin(4x)`, and so on. It is like a ruler. With only the long lines for meters, you can't measure a pen. You need the
small lines, too.

```bash
ros2 run robot_vision learn_picture 7
```

**You should see** the head, the mouth, the shadow, and even the orange spots. It is the same network, and the same number of steps.

## Step 2: what does one ray see?

Now 3D. The network gets a place in the garden: x, y and z. And it answers two things:

- **What color** is it there?
- **How dense** is it there? Air is 0. Stone is a large number. Fog is something between.

But a photo does not show places. It shows pixels. So we take a pixel, and walk from the camera along its ray, as in lesson 23. We cut the ray into pieces, and ask the network at each piece.

Say we start with light 1. Each piece takes away a part of the light, and gives us its color for it. Let's walk through red fog, then green fog. Each one takes **half of what is still there**:

| Piece | Light before | It takes | Light after |
|---|---|---|---|
| Red | 1 | 0.5 | 0.5 |
| Green | 0.5 | 0.25 | 0.25 |

So we see 0.5 red and 0.25 green. Green is just as thick, but it is **behind** the red one, so we see less of it. And behind a wall, the light is 0, so we see nothing. That is why things hide each other, and nobody had to program it!

Only one piece of mathematics is missing. How much does a piece let through?

```python
import numpy as np
print(np.exp(-6.93 * 0.1).round(2))
```

**You should see** `0.5`. The density is 6.93, and the piece is 0.1 m long. More density or a longer piece: less light comes through. A density of 0 gives exactly 1: air takes nothing.

## Step 3: compare, and learn

Now we have everything:

1. Take 512 pixels at random, from all photos.
2. Walk along their 512 rays, and add up the colors.
3. Compare with the real photos.
4. Turn all knobs a little downhill. Again and again.

Think about one wrong wall in the empty air. In one photo, it may look right. But from the side, it stands in the way! Only one garden fits **all photos at once**. This is how the network finds the 3D shape, and nobody ever told it a distance.

**One thing must be known before:** where was the camera for each photo? This is the work of lesson 23. The places in our file come from COLMAP.

Now open [nerf.py](../robot_vision/robot_vision/nerf.py). The function `look` is step 2, and `train` is step 3. The network itself is in [network.py](../robot_vision/robot_vision/network.py), about 50 lines.

## Let the robot dream

The network knows the garden. So let's ask it for a picture from the place of the robot, while the robot drives:

```bash
ros2 launch robot_vision photo.launch.py show:=dream
```

In a second terminal:

```bash
ros2 run robot_vision dream
```

In a third terminal, drive the circle of lesson 23:

```bash
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.25}, angular: {z: 0.13}}"
```

**You should see** two pictures in RViz. *The camera* is the real view. *What the network thinks* comes only from the network: the node `dream` gets the place of the robot, and no picture. Now stop, and drive somewhere else, far away from the circle. The dream gets bad.
The network knows only what the photos showed.

## With a graphics card

Is there CuPy in your folder `gpu_env`, from [lesson 20](20_cpu_and_gpu.md)? Then the same program runs on the card. It uses a larger network, more rays and more steps:

```bash
~/gpu_env/bin/pip install opencv-python-headless
~/gpu_env/bin/python -m robot_vision.nerf
```

![The secret photo: CPU, graphics card, real](images/24_nerf.jpg)

The secret photo, painted from a place that the network never saw. Left: our CPU, after 1500 steps and 90 seconds, wrong by 3.2 %. Middle: our graphics card (RTX 5070 of a laptop), after 6000 steps and 5 minutes, wrong by 1.5 %. Right: the real photo.

## Points or network?

| | Photogrammetry (lesson 23) | NeRF (today) |
|---|---|---|
| What you get | Points and triangles | A network, here only 50 KB |
| Can you measure in it? | Yes, easily | Not directly |
| Can the robot drive around it? | Yes | Not directly |
| Glass, hair, thin leaves | Bad | Good |
| A new view | Holes where points are missing | Looks like a photo, but a little blurred |
| Speed for a new picture | Very fast | Slow: here 900 000 questions for one small picture |

The last line is the big problem of NeRF. The next lesson has an answer.

## Your turn: what does one ray see?

1. Make a new file `ray_color.py` in the folder of `nerf.py`. It is a normal Python program, without ROS.
2. Write `ray_color(density, colors, length)`. `density` has one number for each piece of the ray, from near to far. `colors` has red, green and blue for each piece. `length` is the length of one piece in meters.
3. It returns two things: the color that we see, and the light that is left at the end.
4. In `main`, print the answer for the red and the green fog.

**Hints**

- Start with `light = 1.0` and a black color: `np.zeros(3)`.
- A normal `for` loop is fine. `zip(density, colors)` gives you both together.
- A piece lets `np.exp(-thick * length)` through. So it takes the rest: 1 minus this number.
- First add the color, then make the light smaller. What goes wrong the other way around?

**Check it:**

```bash
ros2 run robot_vision ray_color
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_vision
python3 -m pytest -k ray_color
```

**You should see** the color (0.5, 0.25, 0), the light 0.25, and 8 of 8.

**One step further:** how far away is the thing that we see? Add up *share × distance* instead of *share × color*. Now your NeRF is a depth camera!

**Extra:** find and repair [bug 22](fix_the_bug.md).

## Good to know

- **A real NeRF also gets the direction.** A shiny car looks different from each side. Our stone is not shiny, so we left this out.
- **The exam photos are important.** A network can learn the photos by heart, and still know nothing about the places between them. So always test with something that it never saw.
- **The idea is from 2020.** Each scene took more than a day to learn. Today, good programs need some minutes.
- **The program is small, because we do the derivatives by hand.** Look at `slopes` in `nerf.py`. Large projects use a tool like PyTorch, which finds all derivatives by itself.

## If it does not work

| You see | Do this |
|---|---|
| `No executable found` | Your copy is older than this lesson. Compare `robot_vision/setup.py` with [the newest one](https://github.com/MohammadAlZyout/octagon-ros2-tutorials/blob/main/robot_vision/setup.py), add the missing lines, and build |
| 100 steps need almost a minute | `sudo apt install libopenblas0`, and start it again |
| Still too slow | `ros2 run robot_vision nerf 300` learns only 300 steps |
| `There is no network yet` | First run `nerf` until it says `Done` |
| The dream stays gray | Did you stop `nerf` too early? Let it learn all steps |
| `No module named 'cv2'` | `sudo apt install python3-opencv`. For the graphics card: see the command above |

Next: 3D Gaussian Splatting. Coming soon.
