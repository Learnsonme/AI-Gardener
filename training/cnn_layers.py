import numpy as np
import os 

def sigmoid(z):
    return 1.0/(1.0+np.exp(-z))

def sigmoid_prime(z):
    return sigmoid(z)*(1-sigmoid(z))

def one_hot(label, num_classes=3):
    hot_vectors = np.zeros((num_classes,1))
    hot_vectors[label] = 1
    return hot_vectors

def maxpool_forward(input, size=2, stride=2):
    C, H, W = input.shape
    mask = np.zeros((C,H,W))
    h_out = (H - size)//stride + 1
    w_out = (W - size)//stride + 1
    output = np.zeros((C,h_out,w_out))
    for ch in range(C):
        for h in range(h_out):
            for w in range(w_out):
                region = input[ch,h*stride:h*stride+size,w*stride:w*stride+size]
                m_value = np.max(region)
                cord = np.where(region == m_value)
                i,j = cord[0][0], cord[1][0]
                mask[(ch,h*stride + i,w*stride + j)] = 1
                output[ch,h,w] = m_value
    return output, mask

def maxpool_backward(delta_pooled, mask, size=2, stride=2):
    C, H, W = mask.shape
    _, h_out, w_out = delta_pooled.shape
    delta_input = np.zeros((C,H,W))
    for ch in range(C):
        for h in range(h_out):
            for w in range(w_out):
                region = mask[ch,h*stride:h*stride+size,w*stride:w*stride+size]
                i, j = np.where(region == 1)
                i,j = i[0], j[0]
                delta_input[(ch,h*stride + i,w*stride + j)] = delta_pooled[ch, h, w]
    return delta_input

def conv_forward_pass(input, filters, biases, stride=1):
    C_in, H, W = input.shape
    n_filters, C_in, kH, kW = filters.shape
    H_out = (H - kH)//stride + 1
    W_out = (W - kW)//stride + 1
    output = np.zeros((n_filters, H_out, W_out))
    for f in range(n_filters):
        for i in range(H_out):
            for j in range(W_out):
                region = input[:, i*stride:i*stride+kH, j*stride:j*stride+kW]
                elementwise = region * filters[f]
                total = np.sum(elementwise) + biases[f]
                output[f,i,j] = total
    return output

def conv_backward_biases(delta_z):
    n_filters = delta_z.shape[0]
    nabla_baises = np.zeros(n_filters)
    for f in range(n_filters):
        nabla_baises[f] = np.sum(delta_z[f])
    return nabla_baises

def conv_backward_filters(delta_z, input, filters):
    n_filters, C_in, kH, kW = filters.shape
    _, h_out, w_out = delta_z.shape
    output = np.zeros(filters.shape)
    for f in range(n_filters):
        for i in range(h_out):
            for j in range(w_out):
                region = input[:, i:i+kH, j:j+kW]
                contributions = region * delta_z[f,i,j]
                output[f] += contributions
    return output

def full_forward_cost(user_input, filters, biases, net, y):
    conv_out = conv_forward_pass(user_input, filters, biases)
    activated = sigmoid(conv_out)
    pooled, mask = maxpool_forward(activated)
    x = pooled.flatten().reshape(-1,1)
    output = net.feedforward(x)
    cost = np.sum(((output - y)**2)) / 2
    return cost

def train_an_image(net, input, expected_ouput, filters, baises, stride=1):
    conv_out = conv_forward_pass(input, filters, baises, stride)
    activated = sigmoid(conv_out)
    pooled, mask = maxpool_forward(activated)
    flattened = pooled.flatten().reshape(-1,1)
    output = net.feedforward(flattened)

    nabla_b_net, nabla_w_net, delta_input = net.backprop(flattened, expected_ouput)
    delta_pooled = delta_input.reshape(pooled.shape)
    delta_conv = maxpool_backward(delta_pooled, mask)
    delta_z = delta_conv * sigmoid_prime(conv_out)
    nabla_biases_conv = conv_backward_biases(delta_z)
    nabla_filters_conv = conv_backward_filters(delta_z, input, filters)

    return nabla_filters_conv, nabla_biases_conv, nabla_b_net, nabla_w_net

def save_params(filename, filters, biases_filters, net, size):
    load = {}
    load["filters"] = filters
    load["biases_filters"] = biases_filters
    for index, weight in enumerate(net.weights):
        load[f"w{index}"] = weight
    for index, biases in enumerate(net.biases):
        load[f"b{index}"] = biases
    load["size"] = size

    temp_file = filename + ".tmp"
    with open(temp_file, "wb") as f:
        np.savez(f, **load)
        f.flush()
        os.fsync(f.fileno())
        os.replace(temp_file, filename)

def load_params(filename, net):
    data = np.load(filename)
    filters = data["filters"]
    biases_filters = data["biases_filters"]
    for index in range(len(net.weights)):
        w = data[f"w{index}"]
        if w.shape != net.weights[index].shape:
            raise ValueError(f"weight {index} shape has been mismatched")
        net.weights[index] = w

    for index in range(len(net.biases)):
        b = data[f"b{index}"]
        if b.shape != net.biases[index].shape:
            raise ValueError(f"biases {index} shape has been mismatched")
        net.biases[index] = b

    size = data["size"].tolist()

    return filters, biases_filters, size

def predict(net, input, filters, biases, stride=1):
    conv_out = conv_forward_pass(input, filters, biases, stride)
    activated = sigmoid(conv_out)
    pooled, mask = maxpool_forward(activated)
    flattened = pooled.flatten().reshape(-1,1)
    output = net.feedforward(flattened)
    return output

