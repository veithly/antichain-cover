"""Minimum set cover and exact fractional optimality certificates for small universes."""

from fractions import Fraction
from functools import lru_cache


def _instance(size, masks):
    if type(size) is not int or size < 0:
        raise ValueError("size must be a nonnegative integer")
    masks = tuple(masks)
    if any(type(m) is not int or m < 0 or m.bit_length() > size for m in masks):
        raise ValueError("mask outside universe")
    return masks


def maximal(size, masks):
    """Indices of inclusion-maximal nonempty sets, first representative per tie."""
    masks = _instance(size, masks)
    first = {}
    for i, mask in enumerate(masks):
        if mask:
            first.setdefault(mask, i)
    kept = []
    for m in sorted(first, key=int.bit_count, reverse=True):
        if not any((m & masks[j]) == m for j in kept):
            kept.append(first[m])
    return tuple(kept)


def minimum(size, masks):
    """Return original set indices of a minimum cover, or None if infeasible."""
    masks = _instance(size, masks)
    live = maximal(size, masks)
    choices = [tuple(j for j in live if masks[j] & (1 << i)) for i in range(size)]
    if not all(choices):
        return None

    @lru_cache(maxsize=None)
    def best(left):
        if not left:
            return ()
        branch = min((group for i, group in enumerate(choices) if left & (1 << i)),
                     key=len)
        return min(((j,) + best(left & ~masks[j]) for j in branch), key=len)

    return best((1 << size) - 1)


def _weights(values, length):
    values = tuple(values)
    if len(values) != length or any(type(x) not in (int, Fraction) or x < 0
                                    for x in values):
        raise ValueError("expected nonnegative integer or Fraction weights")
    return values


def certify(size, masks, primal, dual):
    """Check fractional cover and packing; return optimum when objectives match.

    The unit cost primal gives one number per input set. The dual gives one
    number per element, in increasing bit order. Raises ValueError on failure.
    """
    masks = _instance(size, masks)
    x = _weights(primal, len(masks))
    y = _weights(dual, size)
    loads = [0] * size
    for mask, amount in zip(masks, x):
        cost = 0
        while mask:
            bit = mask & -mask
            i = bit.bit_length() - 1
            cost += y[i]
            loads[i] += amount
            mask ^= bit
        if cost > 1:
            raise ValueError("packing overload")
    if any(z < 1 for z in loads):
        raise ValueError("uncovered demand")
    if sum(x) != sum(y):
        raise ValueError("nonzero duality gap")
    return Fraction(sum(y))
