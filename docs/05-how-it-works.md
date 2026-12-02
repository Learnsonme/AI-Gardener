# 5. How the robot thinks

[← Back to README](../README.md)

`robot/main.py` is a loop. Every pass it: **gets a fresh frame → finds the plant → prints/shows what it sees → decides one small move.** The robot always stops between moves, so each photo is sharp.

```
        ┌──────────┐  plant seen 3 frames   ┌──────────┐  plant big enough   ┌──────────┐
        │  SEARCH  │ ─────────────────────► │ APPROACH │ ──────────────────► │ CAPTURE  │
        └──────────┘                        └──────────┘  (or peak stop)     └──────────┘
             ▲            lost for 3 frames      │                                │
             └───────────────────────────────────┘                                ▼
             ▲                                                              ┌──────────┐
             └────────────── old plant out of view ──────────────────────── │  LEAVE   │
                                                                            └──────────┘
```

## The states

**SEARCH**
- No plant: drive a short arc (5 steps right, then 5 left, and so on), then look again.
- Plant seen: hold still and count frames. After `CONFIRM_COUNT` (3) frames in a row, it's confirmed. This stops false alarms like a leg walking past.
- Gives up after `MAX_SEARCH_STEPS` (40).

**APPROACH**
- Steer from the plant's position `cx`: left of the centre band → steer left, right → steer right, inside the band (`DEADZONE`) → straight.
- Short steps (`PULSE_NEAR`) once the plant is big (`SLOW_FRACTION`).
- Stop at `CLOSE_FRACTION`, or when the **peak stop** notices the plant shrinking (too close).
- Plant lost for 3 frames → back to SEARCH.

**CAPTURE**
- Stop, wait 0.5 s, take a fresh photo, save it as `plant_N.jpg`, and classify it with the CNN (`classify.py`).
- The live view shows the photo, the label and all three scores for 3 seconds.
- After `TARGET_PLANTS` plants, the program ends cleanly.

**LEAVE**
- Reverse while steering left (with car-style steering this swings the front **right**), then drive forward steering right until the old plant is out of view.
- Back to SEARCH for the next plant.

## Safety features

- `DRY_RUN = True` prints moves instead of driving, for testing at a desk.
- Every state has a step limit, so it can't drive forever.
- The start switch pauses everything instantly.
- `try / finally` always stops the motors and saves the recording, even after Ctrl+C.
- The camera reopens itself if it stops sending frames.

## Files

| File | Job |
|---|---|
| `main.py` | The state machine |
| `vision.py` | Fresh frames from the camera, LAB mask, plant size and position |
| `motor.py` | `move(steer, drive, duration)` and `stop()` for the L298N |
| `classify.py` | Prepares a photo and runs the CNN |
| `display.py` | Live view web page and frame recording |
| `cnn_layers.py`, `og_network.py` | The neural network |
| `test_forward.py` | Simple motor test |

Next: [The neural network →](06-neural-network.md)
