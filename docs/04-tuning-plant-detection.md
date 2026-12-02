# 4. Tuning plant detection

[← Back to README](../README.md)

The robot finds plants by **colour**, not with AI. This part is in `robot/vision.py`.

## How it works

1. **Blur** the frame a little to remove noise.
2. **Convert to LAB colour space.** L is brightness, A runs green ↔ red, B runs blue ↔ yellow. Green is a low A value. LAB separated plants from my wooden floor and walls much better than HSV.
3. **Threshold:** keep pixels between `lower_lab` and `upper_lab` → a black-and-white mask.
4. **Opening** (5×5) removes small specks. **Closing** (15×15) fills the gaps between leaves, so one plant becomes one blob.
5. Find the **biggest blob**. Its size as a fraction of the picture is `fraction` (how close the plant is), and its centre is `cx` (left/right, used for steering).
6. **Flood guard:** if more than 85 % of the picture is "green", it's probably a false alarm, so it's ignored.

```python
lower_lab = np.array([29, 62, 27])
upper_lab = np.array([255, 120, 255])
```

## Tuning for your plants and light

Use the **live view** (`http://<pi-ip-address>:8000`): the small black-and-white picture in the corner is the mask, and the bar at the bottom shows how much of the view the plant fills.

- **Plant missing in the mask:** raise the middle number of `upper_lab` (120) by 2–3 at a time. It's very sensitive: one step too far and the background floods with white specks. Lowering the first number of `lower_lab` (29) lets darker leaves in.
- **Plant in several pieces:** make the closing kernel bigger (`close_kernel`, try 21×21).
- **Background joins the plant:** make it smaller (11×11).
- **Dark-green or pale yellow-green leaves** are hard for this mask. Dark colours lose their "greenness" in the A channel.

## Distance thresholds (in `main.py`)

These depend on your plant's size, so **measure them**:

| Setting | Meaning |
|---|---|
| `SEEN_FRACTION` | Smallest blob that counts as "a plant is there" |
| `SLOW_FRACTION` | Switch to short steps from here |
| `CLOSE_FRACTION` | Stop and take the photo |
| `GONE_FRACTION` | In LEAVE: the old plant is out of view |

1. Put the rover where you want the photo taken (whole plant in view, about 30–40 cm away).
2. Read "plant fills X %" in the live view.
3. Set `CLOSE_FRACTION` a little below that, and `SLOW_FRACTION` to about two thirds of it.

**Too close is a real problem:** the camera is fixed and low, so up close the leaves go above the picture and the plant *looks smaller*. `main.py` has a **peak stop** for this: if the (averaged) plant size drops below 60 % of the biggest it has seen for 3 frames, it backs up a little and takes the photo.

## Tips

- **Remove other green things** from view: bottles, bins, bags. The robot will happily drive to a green bottle.
- **Don't run it on grass.** Use paving or tiles with potted plants.
- **Light matters:** shade works better than direct sun, and keep the sun behind the camera. Wipe the lens.

Next: [How the robot thinks →](05-how-it-works.md)
