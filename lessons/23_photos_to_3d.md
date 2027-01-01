# 23. From many photos to 3D

In [lesson 22](22_two_eyes.md), two cameras measured the distance, because we knew exactly where both of them were. Today we use only **one** camera. We walk around a thing, and take many photos.
Nobody tells the computer where we stood. It finds that out, too! Books call this **photogrammetry**: measuring with photos.

You need no graphics card for this lesson.

## Look at it first

*Is there no file `photo_points.py` in your copy? Click **Actions > Get new lessons > Run workflow** on GitHub. Then `git pull`, and build.*

```bash
ros2 launch robot_vision photo.launch.py
```

Our robot is in a garden, next to an old stone head. And it has a photo camera that looks to the **left**.

In a second terminal:

```bash
ros2 run robot_vision photo_points
```

Now the robot drives a circle around the head. In a third terminal:

```bash
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.25}, angular: {z: 0.13}}"
```

**You should see** in RViz how the stone head grows, point by point. After about 50 seconds, the circle is closed. Stop the robot with `Ctrl+C`.

The robot takes a photo every 20 cm. The second terminal tells you about each one:

```text
Photo 5: 499 pairs, 472 points. Turned by 7.4 degrees, the wheels say 7.5
```

Read the last part again. The program compared two photos, and it knows how far the camera turned. Without asking the wheels!

How does it do that? In four steps.

## Step 1: special points

Look at your desk through a small hole in a piece of paper. Move the paper a little.

| What is in the hole | When you move it | Can you find this place again? |
|---|---|---|
| A plain wall | Nothing changes | No |
| The edge of the desk | It changes only in one direction | Only almost |
| A **corner** | It changes in every direction | **Yes** |

So the computer looks for corners and spots. Then it describes each one with 128 numbers: where is it bright, where is it dark, and in which direction. The numbers stay almost the same, even when
the picture is turned, or a little darker, or taken from nearer. This method is called **SIFT**, and OpenCV has it ready for us.

## Step 2: who belongs to whom?

Now we have two photos, and about 1000 special points in each. Which ones are the same place on the stone?

Let's make it small: 3 numbers instead of 128. Make a file `tiny_pairs.py` in the folder `~/play`, and run it after every step.

```python
import numpy as np

nose = np.array([9, 2, 5])
second_photo = np.array([[1, 8, 3], [9, 3, 5], [4, 4, 9]])
```

Find it with your own eyes first: which line looks most like 9, 2, 5?

```python
different = np.linalg.norm(second_photo - nose, axis=1)
print(different.round(1))
```

**You should see** `[10.2  1.   6.7]`. The smallest number wins: line 1.

But be careful! Look at a piece of grass:

```python
grass = np.array([5, 5, 6])
lawn = np.array([[5, 6, 7], [6, 5, 7], [1, 1, 1]])
print(np.linalg.norm(lawn - grass, axis=1).round(1))
```

**You should see** `[1.4 1.4 7.5]`. Two places fit equally well. So which one is it? We can't know!

That is why we ask for the best partner **and the second best**. We keep a pair only if the best one is much better:

```python
best, second = np.sort(different)[:2]
print(best < 0.75 * second)
```

**You should see** `True` for the nose. Try the same with the grass: `False`, so we throw it away. A few sure pairs are better than many doubtful ones.

## Step 3: where was the camera?

Hold your hand in front of your face, and move your head to the left. Your hand moves to the right, in front of the wall. Near things move a lot, far things only a little. You know this from lesson 22.

Now think backwards: if I tell you how **every point** moved, can you tell me how your **head** moved? Yes! There is only one movement that explains all of them at once. The computer needs only **five** pairs to calculate it.

And if one of the five is wrong? Then the whole answer is nonsense. So the computer plays a game:

1. Take five pairs at random, and calculate the movement.
2. Ask all the other pairs: do you agree?
3. Do it again and again. The movement with the most votes wins, and the pairs that don't agree are thrown away.

This game is called **RANSAC**, and you will meet it everywhere in robotics.

**One thing is missing.** The photos tell us the direction, but not how far. A big head far away and a small head near by give exactly the same photos! Photos alone have no meters. Our robot has an easy answer: it asks its wheels.
With a phone, you put a ruler into the scene.

## Step 4: two rays meet

You know where both cameras were. Each one sees the nose in some direction. Draw both directions as long lines, called **rays**. Where they meet, there is the nose!

Let's calculate it, seen from above. Camera 1 is at (0, 0) and sees the nose at 45 degrees to the left. Camera 2 is 2 m to the right, and sees it at 45 degrees to the other side:

```text
ray 1: start at (0, 0), and go (1, 1) again and again
ray 2: start at (2, 0), and go (-1, 1) again and again
```

After how many steps do they meet? Say `s` steps on ray 1, and `t` steps on ray 2:

```text
x:  0 + s = 2 - t
y:  0 + s = 0 + t
```

The second line says: s and t are the same. So the first line is s = 2 - s. Then s = 1, and they meet at (1, 1).

This is called **triangulation**. And in 3D, it has one surprise: two real rays **almost never meet exactly**. They miss each other by a millimeter. So we take the place where they are nearest to each other, and the point in the middle.

## Many photos at once

Now the same with photo 2 and 3, then 3 and 4, and so on. But every photo brings a small mistake, and the mistakes add up. So the big programs do one more thing at the end: they move **all cameras and all points** a tiny bit, again and
again, until everything fits best together. It is called **bundle adjustment**.

Let a big program do it with your photos. It is free, and its name is **COLMAP**:

```bash
sudo apt install colmap
mkdir -p ~/model
colmap automatic_reconstructor --image_path ~/stone_photos --workspace_path ~/model --single_camera 1 --data_type video --quality medium --use_gpu 0 --dense 0
```

This takes about a minute. Then look at it:

```bash
colmap gui --import_path ~/model/sparse/0 --database_path ~/model/database.db --image_path ~/stone_photos
```

**You should see** the head in the middle, and a ring of small red cameras around it. That is the circle of your robot. COLMAP never heard about your wheels: it found every place from the photos alone. Turn the view with the left mouse
button, and zoom with the wheel of the mouse.

## From points to a model

COLMAP found between 25 000 and 30 000 points. For a real model, three more steps follow:

1. **Dense cloud:** now that we know all cameras, we do lesson 22 with every photo: compare every pixel with the photos next to it. This gives hundreds of thousands of points. COLMAP needs an NVIDIA graphics card for this step.
2. **Mesh:** connect the points with small triangles. Now it has a surface.
3. **Texture:** glue the photos onto the triangles.

## Good photos, bad photos

| Good | Bad |
|---|---|
| Take a step to the side for each photo | Stand still and only turn: no jump, so no distance |
| Each place is in at least three photos | Big steps: nothing to compare |
| Hold still, with enough light | Blurred photos |
| Clouds, soft light | Too bright: white areas are plain walls again |
| Stone, wood, a face, a garden | Glass, mirrors, shiny metal, white walls |
| One circle low, one circle high | Only one height: our stone head has a **hole on top**, because no photo saw it |

**Try it with your phone!** Put your shoe on a newspaper, walk around it, and take 30 photos. Copy them into a folder, and give this folder to COLMAP.

## Your turn: where do two rays meet?

`photo_points` uses a ready function of OpenCV for step 4. Now write your own.

1. Make a new file `two_rays.py` in the folder of `photo_points.py`. It is a normal Python program, without ROS.
2. Write `meet(place1, ray1, place2, ray2)`. Each one is a NumPy array with x, y and z. It returns two things: the point, and the gap between the two rays in meters.
3. The rays are almost parallel, less than 1 degree? Then it returns `None`. A tiny mistake would move the point by many meters.
4. They meet behind a camera? Then it returns `None`, too.
5. In `main`, print the answer for the two cameras of step 4, both 1 m above the floor.

**Hints**

- A ray may have any length. First make it 1 long: `ray / np.linalg.norm(ray)`.
- For two rays of length 1, `np.linalg.norm(np.cross(ray1, ray2))` is the sine of the angle between them.
- We look for `s` and `t`, so that `place1 + s * ray1` and `place2 + t * ray2` are as near as possible. Write it as `s * ray1 - t * ray2 = place2 - place1`. These are three equations, for x, y and z, with only two unknown numbers.
- `np.linalg.lstsq(table, right_side, rcond=None)[0]` finds the best two numbers. The table has two columns: `np.column_stack([ray1, -ray2])`.
- Behind the camera means: `s` or `t` is negative.

**Check it:**

```bash
ros2 run robot_vision two_rays
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_vision
python3 -m pytest -k two_rays
```

**You should see** the point (1, 1, 1), and 9 of 9.

**One step further:** change one ray a little, as if the camera was wrong by one pixel. How far does the point move? Now put the cameras only 10 cm apart, and do it again.

**Extra:** find and repair [bug 21](fix_the_bug.md).

## Good to know

- **Robots do this all the time.** A robot with one camera finds its own movement this way, while it drives: *visual odometry*. With a map, it is called *visual SLAM*.
- **The order of the photos doesn't matter** for COLMAP. People built models of famous places from thousands of vacation photos of strangers.
- **COLMAP also finds the focal length.** Our camera has 692.8 pixels. From our 53 photos, COLMAP calculated 692.6.
- **Look at the program:** [photo_points.py](../robot_vision/robot_vision/photo_points.py). Each step is one short function: `special_points`, `find_pairs`, `camera_turn` and `meet`.

## If it does not work

| You see | Do this |
|---|---|
| `No executable found`, or the launch file is missing | Your copy is older than this lesson. Compare `robot_vision/setup.py` with [the newest one](https://github.com/MohammadAlZyout/octagon-ros2-tutorials/blob/main/robot_vision/setup.py), add the missing lines, and build |
| `No module named 'cv2'` | `sudo apt install python3-opencv` |
| No new photos | Does the robot drive? It takes a photo only after 20 cm |
| `only 12 pairs` | The step between two photos was too large. Drive slower |
| The cloud has two heads | The robot drove into something, so the wheels are wrong. Start the simulation and `photo_points` again |
| COLMAP says `No good initial image pair found` | Too few photos, or they don't overlap. Drive the whole circle |
| The COLMAP window is white | Click **Render > Reset view** |

Next: [a neural network learns the stone head](24_nerf.md).
