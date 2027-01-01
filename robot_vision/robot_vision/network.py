"""Lesson 24: a small neural network, made only with NumPy. With CuPy instead of NumPy, it runs on the GPU.

xp is NumPy or CuPy, as in lesson 20.
"""
import numpy as np


def waves(xp, places, count):
    """Add fast and slow waves to every place. They help the network to see small things."""
    parts = [places]
    for k in range(count):
        parts += [xp.sin(2.0**k * places), xp.cos(2.0**k * places)]
    return xp.concatenate(parts, axis=1)


class Network:
    """Some layers of numbers, called weights. Learning means: change the weights a little, again and again."""

    def __init__(self, xp, sizes, seed=1):
        """Start with random weights. The sizes are: numbers in, numbers between, ..., numbers out."""
        self.xp = xp
        luck = np.random.default_rng(seed)
        self.tables = []
        for before, after in zip(sizes, sizes[1:]):
            self.tables.append(xp.asarray(luck.normal(0, (2 / before)**0.5, (before, after)).astype(np.float32)))
            self.tables.append(xp.zeros(after, dtype=np.float32))
        self.tables[-2] *= 0.1
        self.speed = [xp.zeros_like(table) for table in self.tables]
        self.size = [xp.zeros_like(table) for table in self.tables]
        self.steps = 0

    def ask(self, numbers):
        """Send the numbers through all layers, and return the answer."""
        self.between = [numbers]
        for i in range(0, len(self.tables), 2):
            numbers = numbers @ self.tables[i] + self.tables[i + 1]
            if i < len(self.tables) - 2:
                numbers = self.xp.maximum(numbers, 0)       # without this, many layers are not better than one
            self.between.append(numbers)
        return numbers

    def learn(self, slope, rate):
        """Go back through all layers, and turn every weight a little downhill. The slope belongs to the last answer."""
        slopes = [None] * len(self.tables)
        for i in range(len(self.tables) - 2, -1, -2):
            before = self.between[i // 2]
            slopes[i], slopes[i + 1] = before.T @ slope, slope.sum(axis=0)
            slope = (slope @ self.tables[i].T) * (before > 0)
        self.steps += 1
        for table, speed, size, new in zip(self.tables, self.speed, self.size, slopes):     # this recipe is called Adam
            speed += 0.1 * (new - speed)
            size += 0.01 * (new * new - size)
            table -= rate * (speed / (1 - 0.9**self.steps)) / (self.xp.sqrt(size / (1 - 0.99**self.steps)) + 1e-8)
