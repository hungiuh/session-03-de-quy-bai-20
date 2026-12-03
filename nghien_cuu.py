"""Đo hiệu quả của bản chậm và bản đệ quy có lru_cache."""

import cProfile
import pstats
from functools import lru_cache


def count_plans_slow(amount):
    if amount < 0:
        return 0
    if amount == 0:
        return 1
    return count_plans_slow(amount - 1) + count_plans_slow(amount - 2) + count_plans_slow(amount - 3)


@lru_cache(maxsize=None)
def count_plans_cached(amount):
    if amount < 0:
        return 0
    if amount == 0:
        return 1
    return (
        count_plans_cached(amount - 1)
        + count_plans_cached(amount - 2)
        + count_plans_cached(amount - 3)
    )


if __name__ == "__main__":
    profiler = cProfile.Profile()
    profiler.enable()
    count_plans_slow(22)
    profiler.disable()

    print("cProfile count_plans_slow(22):")
    pstats.Stats(profiler).sort_stats("calls").print_stats("count_plans_slow")

    count_plans_cached(22)
    print("lru_cache count_plans_cached(22):")
    print(count_plans_cached.cache_info())
