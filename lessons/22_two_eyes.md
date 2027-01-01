# 22. Two eyes

In [lesson 21](21_from_a_picture_to_3d.md), the camera gave us the distance of every pixel. But how can a camera measure a distance at all? Today, we do it ourselves: with two normal
cameras, and nothing else. You have the same system in your head.

You need no graphics card for this lesson.

## Try it with your thumb

1. Hold up your thumb, about 20 cm in front of your face. Close the right eye. Then change: close the left eye. Your thumb **jumps** in front of the wall!
2. Now stretch out your arm, and do it again. The jump is **smaller**.

So: near things jump far, and far things jump only a little. Our two cameras use exactly this. Books call the jump the **disparity**, and two cameras together are a **stereo camera**.

## Look at it first

*Is there no file `two_eyes.py` in your copy? Click **Actions > Get new lessons > Run workflow** on GitHub. Then `git pull`, and build.*

```bash
ros2 launch robot_vision two_eyes.launch.py
```

Our robot has two more cameras now, 12 cm apart. The topics are `/left/image` and `/right/image`. And the room got a pattern. You will see why.

In a second terminal:

```bash
ros2 run robot_vision two_eyes
```

**You should see** the room as 3D points in RViz, as in lesson 21. But this time, no depth camera was used: only two normal pictures. The terminal says how many pixels have a distance, about 84 %.

Look closely: the floor has **steps**. You will understand them in a moment.

## The math you need: from the jump to the distance

It is the rule of three again, as in lesson 21. The focal length of our cameras is 227 pixels. The eyes are 0.12 m apart:

```text
distance = focal length * distance of the eyes / jump
distance = 227 * 0.12 / jump
distance = 27.2 / jump
```

Why? Imagine the left eye looks straight at a box, 2.72 m ahead. The right eye is 0.12 m farther to the right, so it sees the box 0.12 m to its left. How many pixels is that? You know it from
lesson 21: pixels = focal length * side / depth = 227 * 0.12 / 2.72 = **10 pixels**. Now turn it around: 10 pixels, so 2.72 m.

| Jump | Distance | One pixel less | The difference |
|---|---|---|---|
| 20 pixels | 1.36 m | 1.43 m | 0.07 m |
| 10 pixels | 2.72 m | 3.03 m | 0.30 m |
| 5 pixels | 5.45 m | 6.81 m | 1.36 m |

Read the last column again. Near the robot, one wrong pixel is no problem. Far away, it is more than a meter! And there is nothing between 5 and 6 pixels for our program. **That** is where the steps come
from.

## How do we find the jump?

Take a small piece of the left picture. Then look for the same piece in the right picture. Our cameras look in the same direction, so we look only in the **same row**, and only to the **left**.

Try it with one row of a picture. Make a file `tiny_eyes.py` in the folder `~/play`, and run it after every step.

```python
import numpy as np

left = np.array([50, 50, 90, 20, 70, 50, 50])
right = np.array([90, 20, 70, 50, 50, 50, 50])
```

Find it with your own eyes first: where is the piece 90, 20, 70?

```python
piece = left[2:5]
print(piece)
```

**You should see** `[90 20 70]`. Now we put it on the right row, and shift it by 0, 1 and 2 pixels. Every time, we ask: how different are they?

```python
for jump in range(3):
    other = right[2 - jump:5 - jump]
    print(jump, other, abs(piece - other).sum())
```

**You should see**

```text
0 [70 50 50] 70
1 [20 70 50] 140
2 [90 20 70] 0
```

The smallest difference wins: a jump of 2 pixels.

In real pictures, the smallest difference is almost never 0. Two cameras never see exactly the same color. So we never ask "is it the same?". We ask "which one is the **least** different?".

## Careful: small numbers run around in a circle

The colors of a picture are special numbers: `uint8`. They go from 0 to 255, and they cannot be negative. Look what happens:

```python
a = np.array([20], dtype=np.uint8)
b = np.array([50], dtype=np.uint8)
print(a - b)
```

**You should see** `[226]`. Not -30! Like a clock, the number runs backwards past 0, and begins again at the top. There is no error message.

So turn colors into normal numbers **before** you subtract. Our function `gray` does this with `astype(np.float32)`.

## A plain wall has no answer

Start the other room:

```bash
ros2 launch robot_vision two_eyes.launch.py room:=plain
ros2 run robot_vision two_eyes
```

**You should see** almost nothing: only a few edges, and many of these points are wrong. About 18 % of the pixels have a distance.

Cover one eye, and look at a white wall through a paper tube. Can you say which part of the wall you see? Every piece looks the same. So it fits everywhere, and the jump can be anything.

A good program says "I don't know" here. Our `two_eyes` measures how much pattern a piece has. Is there too little, then it gives no answer.

This is also the reason for real accidents of robots: white walls, glass doors, and shiny floors. Some depth cameras help themselves: they shine their own pattern of infrared light on the wall.

## Your turn: how far is the box?

Write a program that measures the distance of one place.

1. Make a new file `find_jump.py` next to `two_eyes.py`. Copy the node from there, and change its names. It needs no publishers.
2. Write `distance(jump)`. It gets pixels, and returns meters.
3. Write `find_jump(left, right, row, column)`. It gets two gray pictures and a place in the left one, and returns the jump in pixels: a whole number from 1 to 48.
4. Is the piece plain? Then it returns `None`.
5. Print the distance of row 90, column 212, once a second.

**Hints**

- Import what exists: `from robot_vision.two_eyes import gray`.
- A piece of 9 x 9 pixels goes 4 pixels to every side: `left[row - 4:row + 5, column - 4:column + 5]`.
- Plain means: the largest and the smallest number of the piece are almost the same. Less than 5 is a good limit.
- Never leave the picture! A negative column is no error in Python: it counts from the other end. So stop the loop before that.
- Remember two things in the loop: the smallest difference so far, and its jump.

**Check it:**

```bash
ros2 run robot_vision find_jump
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_vision
python3 -m pytest -k find_jump
```

**You should see** a jump of 8 pixels, and 3.40 m. That is the orange box. Drive slowly ahead: the jump gets larger, and the distance smaller.

**One step further:** finer than one pixel. Look at the differences of the best jump and of its two neighbors. Is the left neighbor better than the right one? Then the true jump is a little to the left. Books call this *subpixel*.
Does your answer get closer to the depth camera, on `/camera/depth_image`?

**Extra:** find and repair [bug 20](fix_the_bug.md).

## Why is the real program so different?

Your loop measures one place. But we need all 101 760 places, several times a second. So [two_eyes.py](../robot_vision/robot_vision/two_eyes.py) turns the work around. It does not take one piece and try all
jumps. It takes **one jump, for the whole picture at once**, and calculates with whole tables:

```python
for jump in range(1, LARGEST + 1):
    difference[:, jump:] = abs(left[:, jump:] - right[:, :-jump])
    total = piece_sum(difference)
    better = total < smallest
    smallest[better] = total[better]
    jumps[better] = jump
```

Read it slowly: shift the whole right picture, subtract, and add up every piece. Where this jump is better than all before, remember it. 48 rounds, and every pixel has its answer. On my laptop, this takes about 55 ms.

## Good to know

- **Real stereo cameras work the same way**, for example the ZED 2i: two normal cameras, 12 cm apart. They only search more cleverly, and use a graphics card.
- **Eyes farther apart** see farther, because the jumps are larger. But things very near are no longer in both pictures.
- **Real cameras must be calibrated first.** Lenses bend straight lines, and no two cameras look in exactly the same direction. You hold a checkerboard in front of both, in many places. A program calculates how to straighten the
  pictures, until the same thing is in the same row. In the simulation, the cameras are already perfect.
- **Behind things, there is a shadow without an answer.** The left eye sees a strip next to the box that is hidden for the right eye.

## If it does not work

| You see | Do this |
|---|---|
| `No executable found`, or the launch file is missing | Your copy is older than this lesson. Compare `robot_vision/setup.py` with [the newest one](https://github.com/MohammadAlZyout/octagon-ros2-tutorials/blob/main/robot_vision/setup.py), add the missing lines, and build |
| `Waiting for the two eyes` | Did you start `two_eyes.launch.py`, and not the simulation of an older lesson? |
| The jump is always 1 or always 48 | Do you look to the **left**? The column in the right picture is `column - jump` |
| The distance is 100 times too large | 12 cm is 0.12 m |
| The result changes wildly | Did you subtract `uint8` numbers? Use `gray` first |
| `operands could not be broadcast together` | The two pieces have different sizes: one of them is outside of the picture |
| The simulation is slow | Three cameras are much work. Start it with `headless:=true`: then there is no Gazebo window |

Next: [from many photos to 3D](23_photos_to_3d.md).
