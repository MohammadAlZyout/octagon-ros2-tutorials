"""Bug 22: one pen costs 2 dollars. The program should learn that from the receipts. But its guess gets worse and worse.

    ros2 run fix_the_bug bug_22
"""
RECEIPTS = [(1, 2), (3, 6), (2, 4)]         # so many pens, so many dollars


def learn(price, pens, dollars):
    """Look at one receipt, and return a better price."""
    error = price * pens - dollars          # positive: our guess was too high
    slope = 2 * error * pens                # positive: a higher price makes it even worse
    return price + 0.05 * slope


def main():
    """Start with a wrong price, and look at the receipts again and again."""
    price = 0.5
    for step in range(12):
        price = learn(price, *RECEIPTS[step % 3])
        print(f'Step {step + 1:2}: one pen costs {price:.2f} dollars')


if __name__ == '__main__':
    main()
