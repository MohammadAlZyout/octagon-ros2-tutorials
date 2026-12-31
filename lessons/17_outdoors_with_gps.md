# 17. Outdoors with GPS

In a park, there are no walls. The lidar finds almost nothing, so the map of lesson 12 does not help. But above you, there are satellites: the **GPS** tells you where on
Earth you are.

## A walk in the park

```bash
ros2 launch robot_missions park.launch.py
```

**You should see** grass, trees, and three circles: red, yellow and blue. The robot looks east. It stands in Greenwich Park in London. There, the longitude is 0.

```bash
ros2 run robot_missions gps_position
```

**You should see** two numbers, and the last digits always change a little, although the robot stands still. No GPS is exact. Ours is wrong by about 20 cm, and a cheap one
in a phone by 3 to 5 m.

| Number | Says | Where is 0? |
|---|---|---|
| **Latitude** | How far north | At the equator. 90 is the north pole |
| **Longitude** | How far east | In Greenwich |

## The math you need: from degrees to meters

Motors understand meters, not degrees. How long is one degree?

**North:** once around the Earth are 40 075 km, and 360 degrees. So one degree is 40 075 / 360 = 111.32 km, or 111 320 m. That is the same everywhere.

**East:** here, it is different. At the equator, a degree is also 111 320 m. But the lines of longitude come together at the poles, like the pieces of an orange. At the pole, you
can walk through all 360 degrees with a few steps! In between, the cosine of the latitude tells how much is left:

```text
north = (latitude  - start latitude)  * 111320
east  = (longitude - start longitude) * 111320 * cos(start latitude)
```

In Greenwich, the latitude is 51.5 degrees, and cos(51.5) = 0.62. So a degree to the east is only 69 km.

An example: 0.0001 degrees more latitude are 0.0001 * 111 320 = 11 m to the north.

The Earth is round, but a park is so small that we can pretend it is flat. For a few kilometers, the error is tiny.

## Your turn: drive with the GPS

Write a program that drives to the red, the yellow and the blue circle:

```python
PLACES = [(51.477900, 0.000144), (51.477972, 0.000144), (51.477972, 0.000000)]
```

1. Make a new file `gps_drive.py`. Start with a copy of `gps_position.py`.
2. Write `to_meters(latitude, longitude, start_latitude, start_longitude)`. It returns `east, north`. The first message of the GPS is the start.
3. Write `turn_needed(target, heading)`, in radians. It returns the **shortest** turn. Plus is left.
4. The GPS says where you are, but not where you look. Take the heading from `/odometry/filtered`, as in lesson 11: 0 is east.
5. Ten times a second: how far is the place, and in which direction? Turn toward it, and drive when the direction is almost right. Nearer than 0.7 m means: arrived.

### The math you need: the shortest turn

You look at 170 degrees, and want to look at -170. How far do you have to turn? -170 - 170 = -340 degrees, says the computer. Almost once around! But 20 degrees to the left are enough.

There is a trick. Sine and cosine don't care about full turns: 340 degrees to the right, and 20 degrees to the left, are the same place on the circle. So go to the circle, and back again:

```text
turn = target - heading
turn = atan2(sin(turn), cos(turn))
```

`atan2` always answers with the short way, from -180 to 180 degrees.

**Hints**

- `math.cos` and `math.sin` want radians. The latitude is in degrees: `math.radians`.
- The direction to the place is `math.atan2(north, east)`.
- How fast to turn? Take `1.5 * turn`, but never more than 0.8. A large error turns fast, and a small one slowly. This is called a **proportional controller**.
- Drive only when the turn is smaller than 0.5 radians. Otherwise the robot makes large curves.
- Here, your program drives by itself, without Nav2. It does **not** see the trees.

**Check it:**

```bash
ros2 run robot_missions gps_drive
cd ~/ros2_ws/src/octagon-ros2-tutorials/robot_missions
python3 -m pytest -k gps_drive
```

**One step further:** use the lidar, and stop before a tree, as in [lesson 8](08_lidar.md).

**Extra:** find and repair [bug 17](fix_the_bug.md).

## If it does not work

| You see | Do this |
|---|---|
| `Waiting for the GPS` | Is `park.launch.py` running? The house has no GPS |
| The robot turns on the spot forever | Radians and degrees mixed up? |
| It drives in the wrong direction | East is x, and north is y. In `atan2`, north comes first |
| It drives too far to the east | The cosine is missing |

**That was part 4.** Your robot remembers, sees, decides, and finds its way outdoors.

Do you want to work with a real robot now? Then start slowly: wheels in the air first, a low speed, and one person at the emergency stop. Everything else, you already know.
