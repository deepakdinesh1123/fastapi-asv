"""Shared benchmark base classes and runner variance controls."""


class NoisyRunnerSuite:
    """Base suite configured to stabilize measurements on shared CI runners.

    All benchmark classes in this repository inherit from NoisyRunnerSuite so
    warmup, repeat counts, process isolation, and round interleaving remain
    consistent across suites.
    """

    warmup_time = 0.25
    repeat = (5, 15, 20.0)
    min_run_count = 5
    number = 0
    processes = 2
    rounds = 2
    timeout = 60.0
