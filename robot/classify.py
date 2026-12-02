from og_network import Network
import numpy as np
from cnn_layers import load_params, predict
import cv2

#loading the saved network
data = np.load("best.npz")
size = data["size"].tolist()
net = Network(size)
filters, biases_filters, size = load_params("best.npz", net)

labels = ["healthy","wilted", "yellowing" ]

def classify(photo):
    converted_photo = cv2.cvtColor(photo, cv2.COLOR_BGR2RGB) #converts the photo from BGR to RGB
    resized_img = cv2.resize(converted_photo, (64, 64), interpolation=cv2.INTER_AREA) #makes the jagged into an smooth image
    transposed_img = np.transpose(resized_img, (2,0,1))
    output_image = transposed_img / 255
    output = predict(net, output_image, filters, biases_filters)
    class_output = np.argmax(output)
    return labels[class_output], output[class_output,0]

def classify_all(photo):
    # same as classify, but also returns the score for every class (used by display.py)
    converted_photo = cv2.cvtColor(photo, cv2.COLOR_BGR2RGB)
    resized_img = cv2.resize(converted_photo, (64, 64), interpolation=cv2.INTER_AREA)
    transposed_img = np.transpose(resized_img, (2,0,1))
    output_image = transposed_img / 255
    output = predict(net, output_image, filters, biases_filters)
    class_output = np.argmax(output)
    return labels[class_output], output[class_output,0], output

if __name__ == "__main__":
    test_plant = cv2.imread("healthy_test.jpg")
    label, confidence = classify(test_plant)
    print(f"identified it as {label} with a confidence of {confidence:.2f}")
