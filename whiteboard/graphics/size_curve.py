""" helper functions for size adjustment curves """

from pygame.math import clamp

def _delta_size(size: float, abs_incr: float) -> float:
    return min(size * 0.09 * abs_incr, 10)

def incr_single(
    *, size: float, 
    abs_incr: float, is_size_incr: int,
    min_val: float, max_val: float
) -> float:
    """ increment or decrement single numeric value for any 
    symmetric shapes such as squares or circles. unclamped though
    """
    return clamp(size + is_size_incr * _delta_size(size, abs_incr), min_val, max_val)

def incr_double(
    *, size: tuple[float, float], 
    abs_incr: float, is_size_incr: int,
    min_val: float, max_val: float
) -> tuple[float, float]:
    """ increment or decrement rectangular dimensions. this
    return is also unclamped and its indices are type float
    """
    w, h = size
    big = max(size)
    delta = min(max_val, big + is_size_incr * _delta_size(big, abs_incr)) / big
    w *= delta; h *= delta
    w, h = max(min_val, w), max(min_val, h)
    return w, h
