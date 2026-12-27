# G1 command replay

![G1 turn commands and their integrated error](turns.png)

Each column shows one of the two positive G1 planner samples below the
configured 0.30 rad/s minimum. [Download the 576 samples](turns.csv) to
inspect all four signed cases. The first tick is at time zero. The column
`speed` is shared by the two runs. `base_yaw` and `mpc_yaw` are the
respective yaw commands.

The path callback receives a synthetic 0.5 m/s arc five times in every six
timer ticks. Each step advances the test clock by 1/12 s. At the end of each
interval the error equals the running sum of `(mpc_yaw - rate) / 12`.
Sign changes and pause take priority over the normal 250 ms hold.

## Reproduce from this branch

Use an isolated ROS 2 Jazzy environment with NumPy and SciPy. Run from the
repository root. Plotting additionally requires Matplotlib.

```sh
python3 -m unittest -v tests.test_low_yaw_mpc tests.test_low_yaw_control
python3 -m yaw_evidence.replay
python3 yaw_evidence/plot_yaw.py turns.csv turns.png
```

The command publisher is remapped and replaced by an in-memory sink before
any timer callbacks run. The replay measures commands only. It says nothing
about motor tracking, vibration, clearance or hardware validation.

## Separate ROS 2 transport check

The [transport log](transport.json) records a separate run in a container
with networking disabled and only loopback available. Both configurations
used a real single-threaded executor, synthetic odometry and paths, a
remapped command topic, and a subscriber timing the received messages.
Each segment lasted 4.25 seconds. The first two readings were excluded
from the integration. Timestamps and switch counts can vary. The check
also covered pause, reverse, an ordinary turn, stale stop and handoff.
The chart above uses the deterministic replay.

The files in this directory are review material in the contributor's fork.
They are excluded from the implementation branch.
