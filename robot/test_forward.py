# test_forward.py - drive the rover straight forward for a short time.
# Usage:  python3 test_forward.py         (0.5 s)
#         python3 test_forward.py 1.0     (1 s)
import sys
from time import sleep
from motor import move, stop

duration = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5

try:
    print("starting in 2 seconds...")
    sleep(2)                      # time to step back from the rover
    print(f"forward for {duration}s")
    move(0, 1, duration)          # steer straight, drive forward
    print("done")
finally:
    stop()                        # motors always off at the end, even after Ctrl+C
