import numpy as np
from cnn_layers import train_an_image, save_params, load_params, predict, one_hot, full_forward_cost
from og_network import Network
import os

biases_filter = np.random.randn(8)
filters = np.random.randn(8,3,5,5)
nabla_filters = np.zeros(filters.shape)
nabla_biases_conv = np.zeros(biases_filter.shape)

size = [7200,70,3]
net = Network(size)
if os.path.exists("checkpoint.npz"):
    filters, biases_filter, size = load_params("checkpoint.npz", net)
nabla_biases_network = [np.zeros((y,1)) for y in size[1:]]
nabla_weights_network = [np.zeros((y,x)) for x,y in zip(size[:-1], size[1:])]
eta = 0.05
epochs = 50
batch_size = 32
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

n_per_classes = images_w.shape[0]


best_acc = 0
if os.path.exists("best_acc.txt"):
    with open("best_acc.txt", "r") as f:
        best_acc = float(f.read())

if not os.path.exists("train_log.csv"):
    start_epoch = 100
    with open("train_log.csv", "w") as f:
        f.write("epoch,accuracy,avg_cost\n")
else:
    with open("train_log.csv", "r") as f:
        start_epoch = len(f.readlines()) - 1

print(F"starting at epoch {start_epoch}") 

for epoch in range(1,epochs+1):

    idx_h = np.random.choice(images_h.shape[0],n_per_classes,replace=False)
    sample_h = images_h[idx_h]
    sample_labels_h = labels_h[idx_h]
    idx_y = np.random.choice(images_y.shape[0],n_per_classes,replace=False)
    sample_y = images_y[idx_y]
    sample_labels_y = labels_y[idx_y]

    combined_array_images = np.concatenate((sample_h,images_w,sample_y), axis=0)
    combined_array_labels = np.concatenate((sample_labels_h,labels_w, sample_labels_y), axis=0)

    idx_combined = np.random.choice(combined_array_images.shape[0],combined_array_images.shape[0],replace=False)
    sample_images_combined = combined_array_images[idx_combined]
    sample_labels_combined = combined_array_labels[idx_combined]

    for i in range(0, sample_images_combined.shape[0], batch_size):
        batch_labels = sample_labels_combined[i: i+ batch_size]
        batch_images = sample_images_combined[i: i+ batch_size]
        n = len(batch_images)
        for image, labels in zip(batch_images, batch_labels):
            label_vector = one_hot(labels)
            nabla_filters_out, nabla_biases_filter_out, nabla_b_net_out, nabla_w_net_out = train_an_image(net, image, label_vector, filters, biases_filter)
            nabla_filters += nabla_filters_out
            nabla_biases_conv += nabla_biases_filter_out
            nabla_biases_network = [nbn + nbno for nbn, nbno in zip(nabla_biases_network, nabla_b_net_out)]
            nabla_weights_network = [nwn + nwno for nwn, nwno in zip(nabla_weights_network, nabla_w_net_out)]
        net.weights = [w - (eta / n) * nw for w, nw in zip(net.weights, nabla_weights_network)]
        net.biases = [b - (eta / n) * nb for b, nb in zip(net.biases, nabla_biases_network)]
        filters = filters - (eta / n) * nabla_filters
        biases_filter = biases_filter - (eta / n) * nabla_biases_conv
        nabla_filters = np.zeros(filters.shape)
        nabla_biases_conv = np.zeros(biases_filter.shape)
        nabla_biases_network = [np.zeros((y,1)) for y in size[1:]]
        nabla_weights_network = [np.zeros((y,x)) for x,y in zip(size[:-1], size[1:])]

    correct = 0
    total_cost = 0
    accuracy_images = val_images
    accuracy_labels = val_labels
    total = len(accuracy_images)
    for image, label in zip(accuracy_images, accuracy_labels):
        given_output = predict(net, image, filters, biases_filter)
        total_cost += full_forward_cost(image, filters, biases_filter, net, one_hot(label))
        given_output = np.argmax(given_output)
        if given_output == label:
            correct += 1
    accuracy = correct / total
    avg_cost = total_cost / total
    with open("train_log.csv", "a") as f:
        cumulative = start_epoch + epoch 
        f.write(f"{cumulative},{accuracy},{avg_cost}\n")
    save_params("checkpoint.npz", filters, biases_filter, net, size)
    if accuracy > best_acc:
        best_acc = accuracy
        save_params("best.npz", filters, biases_filter, net, size)
        with open("best_acc.txt", "w") as f:
            f.write(str(best_acc))
    print(f"epoch {cumulative}: accuracy {accuracy}, avg cost {avg_cost}")
