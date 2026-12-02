# 7. Troubleshooting and lessons learned

[← Back to README](../README.md)

Most of my build time went into these problems. Hopefully this saves you some.

## Power (the biggest lesson)

| Symptom | Cause | Fix |
|---|---|---|
| Wheels spin in the air but the rover won't move on the floor | Not enough current: weak cells, thin wires, or a driver with a current limit | Thick wire, high-drain cells, a driver rated 10 A+ |
| Tyres twitch, then stop; driver stays cool | Driver cutting out: battery voltage drops too low (I measured only 7.4 V with 2 cells), or the board's current limit (DRV8871) | Use 3 cells in series (11–12.6 V). Don't use a DRV8871 for a 380 drive motor |
| Strong at first, weak after a few minutes | Cheap cells sag as they drain, and the L298N and motor heat up | Good cells; short runs with cool-down breaks; a MOSFET driver |
| A cell reads far below 3 V (mine read 1.67 V) | Over-discharged and damaged | **Don't charge it.** Recycle it. Never leave the pack connected when not in use |
| Cells stop charging around 3.9 V | Worn cells | Replace them with matched, good-quality cells |
| A thin wire smoked | Motor current through crocodile clip leads | Thick wire and screw terminals or solder. Fuse right at the battery |
| Pi shows red LED only, no SSH | Pi under-powered (2-cell pack too drained for the 5 V converter) | Charged cells, or a 5 V 3 A power bank. Check with `vcgencmd get_throttled` (`0x0` = OK) |
| Rover suddenly can't move | Something touching a wheel: my fuse holder was rubbing on it | Tie all wires and parts away from the wheels and steering |

## Software

| Symptom | Cause | Fix |
|---|---|---|
| `lgpio.error: 'GPIO busy'` | Another copy of the program is running: the auto-start service, or a run paused with **Ctrl+Z** | `sudo systemctl stop gardener`; `ps aux \| grep python`, then `kill -9 <number>`. Always stop with **Ctrl+C** |
| `select() timeout` / "Camera did not work" | Camera not connected, loose USB cable, or the camera got stuck | Check `ls /dev/video*`, replug firmly. `main.py` uses MJPG and reopens the camera automatically |
| Motor runs by itself after the program ends | GPIO pins "float" when no program controls them | Motor power off before stopping the program. 10 kΩ pull-down resistors on IN/EN |
| Recorded video won't open | An `.mp4` is only finished when the program closes properly | Now frames are saved as JPGs, so nothing is lost. Make the video with `ffmpeg` |
| Rover drives to a bottle | The colour mask finds anything green | Clear green objects out of view |
| Rover drives into the plant | Plant looks *smaller* up close (leaves above the fixed camera) | Measure `CLOSE_FRACTION`; the peak stop handles the rest |
| Stops after a few centimetres | The mask jumps between two parts of the plant | Closing step in `vision.py`; the peak stop averages 3 frames |
| SEARCH sits still forever | A plant is seen but below `SEEN_FRACTION` | `SEEN_FRACTION` must be close to `MIN_AREA` |
| CNN gives odd results on the Pi | Photo prepared differently from training | Convert BGR→RGB and use `INTER_AREA` (see `classify.py`) |

## General advice

1. **Plan the power system first.** Batteries and the motor driver decide everything else.
2. **Test on the real floor early.** Many problems only appear under load.
3. **Test one thing at a time:** wheels in the air, then `DRY_RUN`, then the floor.
4. **Measure, don't guess:** a multimeter and the live view's numbers solved most of my problems.
5. **Spend money on batteries, chargers and motor drivers;** save it on everything else.
