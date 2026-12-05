"""Homework 4, Problem 2: Functional programming with generators."""

import functools
import itertools

from p1_Walcott_Justice import rnd_gen


# Part a)
def gen_rndtup(m):
    """Yields an infinite sequence of random tuples (a, b), 0 <= a <= b < m."""
    rnd = rnd_gen(1, -1)
    while True:
        a = next(rnd) % m
        b = next(rnd) % m
        yield (min(a, b), max(a, b))


def part_b():
    """Displays the first 8 tuples from gen_rndtup(10) with a + b >= 6."""
    tuples = itertools.islice(
        itertools.filterfalse(lambda t: t[0] + t[1] < 6, gen_rndtup(10)), 8)
    print('b)', list(tuples))


def part_c():
    """Displays the first 8 tuples (a, b) with 0 <= a <= b <= 100."""
    pairs = ((a % 101, b % 101)
             for a, b in zip(rnd_gen(1, -1), rnd_gen(2, -1)))
    good_pairs = ((a, b) for a, b in pairs if a <= b)
    print('c)', end=' ')
    for a, b in itertools.islice(good_pairs, 8):
        print((a, b), end=' ')
    print()


def part_d():
    """Displays the first 10 random numbers in [0, 100] divisible by 13."""
    numbers = itertools.islice(
        filter(lambda x: x % 13 == 0,
               map(lambda x: x % 101, rnd_gen(1, -1))), 10)
    print('d)', list(numbers))


def part_e():
    """Displays the component-wise sum of the first 10 tuples with a+b >= 5."""
    tuples = itertools.islice(
        filter(lambda t: t[0] + t[1] >= 5, gen_rndtup(10)), 10)
    total = functools.reduce(
        lambda s, t: tuple(map(lambda x, y: x + y, s, t)), tuples, (0, 0))
    print('e)', total)


def main():
    """Runs parts a) - e)."""
    print('a)', list(itertools.islice(gen_rndtup(10), 8)))
    part_b()
    part_c()
    part_d()
    part_e()


if __name__ == '__main__':
    main()
