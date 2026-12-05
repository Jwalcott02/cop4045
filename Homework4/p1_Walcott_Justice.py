"""Homework 4, Problem 1: Linear congruential random number generator.

X_{n+1} = (a * X_n + c) mod m, with m = 2**32, a = 22695477, c = 1.
"""

M = 2 ** 32
A = 22695477
C = 1


class RndSeq:
    """Iterator that produces n pseudo-random numbers starting from seed x0.

    If n < 0 the sequence is infinite.
    """

    def __init__(self, x0, n):
        """Initializes the sequence with seed x0 and length n."""
        if not 0 <= x0 < M:
            raise ValueError('seed must satisfy 0 <= x0 < m')
        self._x = x0
        self._n = n
        self._count = 0

    def __iter__(self):
        """Returns the iterator object (self)."""
        return self

    def __next__(self):
        """Returns the next pseudo-random number or raises StopIteration."""
        if 0 <= self._n <= self._count:
            raise StopIteration
        self._x = (A * self._x + C) % M
        self._count += 1
        return self._x


def rnd_gen(x0, n):
    """Generator yielding n pseudo-random numbers from seed x0.

    If n < 0 the generator produces an infinite sequence.
    """
    x = x0
    count = 0
    while n < 0 or count < n:
        x = (A * x + C) % M
        count += 1
        yield x


def main():
    """Demonstrates the RndSeq class and the rnd_gen generator with seed 2."""
    print('RndSeq(2, 10): ', [i for i in RndSeq(2, 10)])
    print('rnd_gen(2, 10):', [i for i in rnd_gen(2, 10)])


if __name__ == '__main__':
    main()
