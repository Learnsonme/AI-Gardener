import numpy as np
from cnn_layers import predict, load_params
from og_network import Network

data = np.load("best.npz")
size = data["size"].tolist()
net = Network(size)

filters, biases_filters, size = load_params("best.npz", net)

n_val = 50
rng = np.random.default_rng(42)
labels_h = np.load("trainning_array/labels_healthy.npy")
images_h = np.load("trainning_array/images_healthy.npy")

perm_h = rng.permutation(images_h.shape[0])
val_images_h = images_h[perm_h[:n_val]]
val_labels_h = labels_h[perm_h[:n_val]]
images_h = images_h[perm_h[n_val:]]
labels_h = labels_h[perm_h[n_val:]]


labels_w = np.load("trainning_array/labels_wilted.npy")
images_w = np.load("trainning_array/images_wilted.npy")

perm_w = rng.permutation(images_w.shape[0])
val_images_w = images_w[perm_w[:n_val]]
val_labels_w = labels_w[perm_w[:n_val]]
images_w = images_w[perm_w[n_val:]]
labels_w = labels_w[perm_w[n_val:]]

labels_y = np.load("trainning_array/labels_yellowing.npy")
images_y = np.load("trainning_array/images_yellowing.npy")

perm_y = rng.permutation(images_y.shape[0])
val_images_y = images_y[perm_y[:n_val]]
val_labels_y = labels_y[perm_y[:n_val]]
images_y = images_y[perm_y[n_val:]]
labels_y = labels_y[perm_y[n_val:]]

val_images = np.concatenate((val_images_h, val_images_w, val_images_y), axis=0)
val_labels = np.concatenate((val_labels_h, val_labels_w, val_labels_y), axis=0)

grid = np.zeros((3,3), dtype=int) # why do we use int dtype what does it do
for img, label in zip(val_images, val_labels):
    output = predict(net,img, filters, biases_filters)
    max_val = np.argmax(output)
    grid[label, max_val] += 1

print(grid)
print("----------------------------")
print(grid.sum(axis=1))