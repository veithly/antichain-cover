from fractions import Fraction
from itertools import combinations
from random import Random
from unittest import TestCase

from antichain_cover import certify, maximal, minimum


def union(masks):
    out = 0
    for mask in masks:
        out |= mask
    return out


def brute(size, masks):
    for k in range(len(masks) + 1):
        if any(union(c) == (1 << size) - 1 for c in combinations(masks, k)):
            return k
    return None


class TestCover(TestCase):
    def test_boundaries(self):
        self.assertEqual(minimum(0, []), ())
        self.assertEqual(minimum(0, [0]), ())
        self.assertIsNone(minimum(1, []))
        self.assertIsNone(minimum(3, [1, 4]))
        self.assertEqual(certify(0, [], [], []), 0)

    def test_dominance(self):
        self.assertEqual(maximal(4, [0, 1, 3, 3, 8, 12]), (2, 5))
        self.assertEqual(minimum(4, [0, 1, 3, 3, 8, 12]), (2, 5))
        self.assertEqual(minimum(4, iter([1, 15, 7])), (1,))

    def test_bad_masks(self):
        for n, sets in [(-1, []), (3, [8]), (2, [-1]), (0, [1]), (2, [True])]:
            with self.assertRaises(ValueError):
                minimum(n, sets)

    def test_gap(self):
        masks = [3, 5, 6]
        half = [Fraction(1, 2)] * 3
        self.assertEqual(len(minimum(3, masks)), 2)
        self.assertEqual(certify(3, masks, half, half), Fraction(3, 2))

    def test_invalid_certificates(self):
        for x, y in [([1], [1, 1]), ([0], [0, 0]), ([2], [1, 0]),
                     ([1], [-1, 2]), ([1.0], [1, 0]), ([1], [1])]:
            with self.assertRaises(ValueError):
                certify(2, [3], x, y)

    def test_against_brute(self):
        rng = Random(173)
        for _ in range(2000):
            size = rng.randrange(9)
            masks = [rng.randrange(1 << size) for _ in range(rng.randrange(11))]
            witness = minimum(size, masks)
            self.assertEqual(None if witness is None else len(witness), brute(size, masks))
            if witness is not None:
                self.assertEqual(union(masks[j] for j in witness), (1 << size) - 1)
                self.assertEqual(len(set(witness)), len(witness))
