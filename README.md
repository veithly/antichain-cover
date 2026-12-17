# antichain-cover

A small Python 3.10+ reference implementation of exact unit-cost set cover.
No dependencies. Represent each available set by an integer: bit i marks
membership of element i. Supply the universe size separately so isolated
elements are not silently ignored.

    >>> from antichain_cover import maximal, minimum, certify
    >>> masks = [1, 3, 3, 12]
    >>> maximal(4, masks)
    (1, 3)
    >>> minimum(4, masks)
    (1, 3)
    >>> minimum(5, masks) is None
    True

Every dominated set can be replaced by a superset at no extra cost. For
each remaining subproblem choose an uncovered element with few candidate
sets. Every solution uses at least one such set; try all those choices,
cache by uncovered mask, and return indices into the original input.
The empty universe needs no sets. Costs must be uniform. In the worst
case there are exponentially many states and recursion depth can reach
the universe size; this is designed for small universes.

The separate certificate checker accepts nonnegative integers and
fractions, not floats. It checks every original set, including duplicates,
then uses equal primal and dual objectives to certify the fractional
optimum. It does not generate fractional solutions.

    >>> from fractions import Fraction
    >>> triangle = [3, 5, 6]
    >>> half = [Fraction(1, 2)] * 3
    >>> certify(3, triangle, half, half)
    Fraction(3, 2)
    >>> len(minimum(3, triangle))
    2

Run tests with `python -m unittest -q` and
`python -m doctest README.md *.py`. The tests include 2,000 seeded
comparisons against exhaustive subset enumeration. MIT license.
