# AI Gardener 🌱🤖

A small, low-cost robot that **finds a plant, drives to it, takes a photo and checks its health** with a convolutional neural network (CNN) written **from scratch in NumPy**, running on a Raspberry Pi.

It was my first robotics project, built at home on an upcycled RC car, and entered in WAICY 2026 (AI Showcase track). This repo is a build manual, so anyone with basic electronics skills can make their own.

**▶ Watch the demo:** https://youtu.be/nFIvU3PDWVg

<p align="center"><a href="https://youtu.be/nFIvU3PDWVg"><img src="https://img.youtube.com/vi/nFIvU3PDWVg/hqdefault.jpg" width="60%" alt="AI Gardener demo video"></a></p>

<p align="center">
  <img src="docs/images/live_view.jpg" width="45%">
  <img src="docs/images/result_wilted.jpg" width="45%">
  <br><i>What the rover sees while approaching (left) and the result after it takes the photo (right).</i>
</p>

## What it does

1. **SEARCH:** drives in short arcs, stopping to look, until the camera sees a plant.
2. **APPROACH:** steers toward the plant and slows down as it gets close.
3. **CAPTURE:** stops, takes a photo and classifies it as **healthy**, **wilted** (needs water) or **yellowing** (nutrient deficiency), in about 1 second on the Pi.
4. **LEAVE:** reverses while turning away, then searches for the next plant.

A person always checks the result before watering or fertilising: the robot points out problems, the human decides.

<p align="center"><img src="docs/images/rover_in_garden.jpg" width="70%"><br><i>The AI Gardener on the garden path: upcycled RC car, Raspberry Pi and webcam.</i></p>

## How it works (short version)

| Part | How |
|---|---|
| Finding the plant | Colour mask in the LAB colour space (OpenCV), biggest green blob → position (left/right) and size (how close) |
| Moving | A simple state machine (SEARCH → APPROACH → CAPTURE → LEAVE) driving an L298N motor driver |
| Classifying | My own CNN: 8 conv filters (5×5×3) → sigmoid → 2×2 max pool → 7,200 → 70 → 3 outputs |
| Training | 10,774 images, balanced to 572 per class each epoch, ~20 hours on a home PC (CPU only) |
| Result | About **72–75 %** accuracy on 150 images it never trained on |

<p align="center"><img src="docs/images/cnn_feature_maps.jpg" width="70%"><br><i>The 8 feature maps my trained filters produce from a real rover photo.</i></p>

## Build manual

| Step | Guide |
|---|---|
| 1 | [Parts list](docs/01-parts-list.md) |
| 2 | [Wiring and power](docs/02-wiring.md) |
| 3 | [Raspberry Pi setup](docs/03-pi-setup.md) |
| 4 | [Tuning plant detection](docs/04-tuning-plant-detection.md) |
| 5 | [How the robot thinks (state machine)](docs/05-how-it-works.md) |
| 6 | [The neural network and training it](docs/06-neural-network.md) |
| 7 | [Troubleshooting and lessons learned](docs/07-troubleshooting.md) ← read this before buying batteries! |

## Repo layout

```
robot/      code that runs on the Raspberry Pi (main.py is the program)
training/   code to prepare the dataset and train the CNN on a PC
docs/       the build manual
```

## Quick start (on the Pi)

```bash
cd robot
python3 test_forward.py 1.0   # wheels in the air first: should drive forward for 1 s
python3 main.py               # flip the start switch to begin
```
Then open `http://<pi-ip-address>:8000` on a laptop on the same Wi-Fi to watch the live view.

## Known limitations

- The colour mask finds **anything green** (bottles, bins, grass) and struggles with very pale or dark leaves.
- The camera is fixed and low, so it works best with **small potted plants**.
- About 72–75 % accuracy, and most training photos are from the internet, not from gardens in Bahrain.
- Cheap batteries limit runtime and torque (see [lessons learned](docs/07-troubleshooting.md)).

## Next steps

High-drain batteries and a stronger MOSFET motor driver, an ESP32 to handle the motors, a trained plant detector instead of the colour mask, and retraining on photos taken by the rover itself.

## Credits

- The fully connected network (`og_network.py`) is Michael Nielsen's `network.py` from [Neural Networks and Deep Learning](http://neuralnetworksanddeeplearning.com/) (MIT licence). I extended it with my own convolution, max pooling and backpropagation through them (`cnn_layers.py`).
- Datasets: public plant images from Kaggle, GitHub and Mendeley Data (the images and training arrays are not included in this repo).
- An AI assistant helped explain concepts and review code.

Built by Hariyank ([@Learnsonme](https://github.com/Learnsonme)).
