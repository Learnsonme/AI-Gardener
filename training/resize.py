from PIL import Image
import numpy as np
import os

def sigmoid(z):
    return 1 / (1 +e(-z))

def process_image(path, size=(64,64)):
    with Image.open (path) as img:
        img = img.convert("RGB")
        resized_img = img.resize(size)
        a = np.array(resized_img)
        transposed_a = np.transpose(a,(2,0,1))
        normalized = transposed_a / 255
        return normalized

def main_loop(folder_path , label):
    labels = []
    images = []
    for dirpath, dirnames, filename in os.walk(folder_path):
        for img in filename:
            path_img = os.path.join(dirpath, img)
            try:
                output = process_image(path_img)
                images.append(output)
                labels.append(label)
            except Exception as E:
                print(f"image {img} has {E} error!")
                continue
    return labels, images

labels_h, images_h = main_loop("dataset/healthy", 0)
labels_w, images_w = main_loop("dataset/wilted", 1)
labels_y, images_y = main_loop("dataset/yellowing", 2)

images_h = np.array(images_h)
images_w = np.array(images_w)
images_y = np.array(images_y)

labels_h = np.array(labels_h)
labels_w = np.array(labels_w)
labels_y = np.array(labels_y)

np.save("trainning_array/labels_healthy.npy", labels_h)
np.save("trainning_array/images_healthy.npy", images_h)
np.save("trainning_array/labels_wilted.npy", labels_w)
np.save("trainning_array/images_wilted.npy", images_w)
np.save("trainning_array/labels_yellowing.npy", labels_y)
np.save("trainning_array/images_yellowing.npy", images_y)

print(images_h.shape, images_w.shape, images_y.shape)
print(labels_h.shape, labels_w.shape, labels_y.shape)
