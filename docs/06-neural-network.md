# 6. The neural network

[← Back to README](../README.md)

No TensorFlow or PyTorch: the whole CNN is NumPy. I started from Michael Nielsen's `network.py` ([Neural Networks and Deep Learning](http://neuralnetworksanddeeplearning.com/), MIT licence), which only has fully connected layers, and added a convolution layer, max pooling, and backpropagation through both (`cnn_layers.py`).

## Architecture

```
photo → resize 64×64 RGB → ÷255 → shape (3, 64, 64)
      → convolution: 8 filters of 5×5×3          → (8, 60, 60)
      → sigmoid
      → max pool 2×2                             → (8, 30, 30) = 7,200 numbers
      → fully connected: 7,200 → 70 → 3 (sigmoid)
      → biggest output wins: healthy / wilted / yellowing
```

<p align="center">
  <img src="images/cnn_feature_maps.jpg" width="48%">
  <img src="images/cnn_layers.jpg" width="48%">
</p>

The scores are sigmoid outputs, so they don't add up to 1. Read them as "how strongly the network leans to each class", not exact probabilities.

## Dataset

| Class | Label | Images |
|---|---|---|
| Healthy | 0 | 4,609 |
| Wilted | 1 | 573 |
| Yellowing (nutrient deficiencies, subfolders combined) | 2 | 5,592 |
| **Total** | | **10,774** |

Sources: public datasets from Kaggle, GitHub and Mendeley Data. The images and the prepared training arrays are not included in this repo; use any plant-health image dataset sorted into the three classes, and respect its licence.

Put the images in `dataset/healthy`, `dataset/wilted` and `dataset/yellowing` (subfolders are fine), next to the training scripts.

## Training (on a PC)

```bash
cd training
mkdir -p trainning_array
python3 resize.py          # → trainning_array/*.npy  (needs Pillow and NumPy)
python3 train_network.py   # trains, saves checkpoint.npz, best.npz, train_log.csv
python3 evaluate.py        # confusion matrix of best.npz on the validation images
```

How `train_network.py` works:

- **Validation set:** 50 images per class (150 total) are set aside with a fixed seed and never trained on.
- **Balanced sampling:** there are only 573 wilted images, so each epoch uses **572 random images from each class**. Otherwise the network learns to guess "yellowing".
- **Mini-batches of 32**, reshuffled every epoch so it can't learn the order.
- Learning rate `eta = 0.05`, quadratic cost, sigmoid everywhere.
- Saves `checkpoint.npz` every epoch (training resumes from it) and `best.npz` whenever validation accuracy improves.
- CPU only: about **7 minutes per epoch** on an Intel i3-12100F, about 20 hours in total.

Copy the resulting `best.npz` into `robot/` on the Pi.

## Results

Validation accuracy stabilised around **72–75 %** (random guessing would be 33 %). Confusion matrix of `best.npz` on the 150 validation images (rows = true class, columns = predicted):

| | healthy | wilted | yellowing |
|---|---|---|---|
| **healthy** | 33 | 7 | 10 |
| **wilted** | 8 | 41 | 1 |
| **yellowing** | 9 | 3 | 38 |

That's 112 / 150 = 74.7 %. Healthy is the weakest class: it gets confused with both others.

## Preparing a photo on the robot

`classify.py` must prepare photos **exactly like the training images**, or accuracy drops:

1. OpenCV gives **BGR**; training used **RGB** (Pillow), so convert first.
2. Resize to 64 × 64 with `INTER_AREA` (averages pixels like Pillow does).
3. Transpose to (3, 64, 64) and divide by 255.

## Ideas to improve it

- Retrain with photos taken **by the rover itself**, in real gardens.
- Crop the photo to the plant before classifying (the dataset is mostly close-ups of leaves).
- Cross-entropy cost instead of quadratic, more filters, and data augmentation (flips, rotations, brightness).
- Log training accuracy too, to tell under-fitting from over-fitting.

Next: [Troubleshooting and lessons learned →](07-troubleshooting.md)
