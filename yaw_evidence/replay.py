"""Reproduce the G1 command traces from the tests on a sourced ROS 2 system."""

import csv
from pathlib import Path

from tests.test_low_yaw_control import TimerTests, arc


def measure(enabled, rate):
    case = TimerTests()
    try:
        case.start(enabled=enabled)
        path = arc(0.5, rate)
        samples = []
        for tick in range(144):
            message = case.tick(path if tick % 6 != 5 else None)
            samples.append((message.linear.x, message.angular.z))
        return samples
    finally:
        case.doCleanups()


def replay(destination):
    with destination.open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["model", "rate", "tick", "speed", "base_yaw", "mpc_yaw"])
        for i in [-2, -1, 1, 2]:
            rate = i * 0.75 / 7
            default = measure(False, rate)
            candidate = measure(True, rate)
            error = peak = 0.0
            changes = 0
            last = 0.0
            for k, ((vx, base), (v, yaw)) in enumerate(
                zip(default, candidate, strict=True)
            ):
                assert vx == v and base == 0
                error += (yaw - rate) / 12
                peak = max(peak, abs(error))
                changes += last != yaw
                last = yaw
                writer.writerow(["g1", rate, k, v, base, yaw])
            print(f"{rate:+.6f} rad/s  peak {peak:.6f} rad  switches {changes}")


if __name__ == "__main__":
    replay(Path("turns.csv"))
