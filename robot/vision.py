import cv2
import time
import numpy as np
FLOOD_LIMIT = 0.85  # raised: after closing, a plant up close can fill a lot of the view
MIN_AREA = 0.01
lower_lab = np.array([29, 62, 27])
upper_lab = np.array([255, 120, 255])
kernel = np.ones((5,5), np.uint8)
close_kernel = np.ones((15,15), np.uint8)  # joins nearby leaves into one blob
def make_mask(frame):
    blurred_image = cv2.GaussianBlur(frame, (5, 5), 0)
    lab_image = cv2.cvtColor(blurred_image, cv2.COLOR_BGR2LAB)
    final_image = cv2.inRange(lab_image, lower_lab, upper_lab)
    final_image_morphed = cv2.morphologyEx(final_image, cv2.MORPH_OPEN, kernel)   # remove small specks
    final_image_morphed = cv2.morphologyEx(final_image_morphed, cv2.MORPH_CLOSE, close_kernel)  # fill gaps between leaves
    return final_image_morphed

def analyze(frame):
    mask = make_mask(frame)
    height, width = mask.shape
    if (np.count_nonzero(mask) / (height*width)) > FLOOD_LIMIT:
        return None
    blobs, heirarchy = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if len(blobs) == 0:
        return None
    max_blob = max(blobs, key=cv2.contourArea)
    largest_area = cv2.contourArea(max_blob)
    fraction = largest_area / (height*width)
    if  fraction < MIN_AREA:
        return None
    m = cv2.moments(max_blob)
    if m["m00"] == 0:
        return None
    cx = m["m10"] / m["m00"]
    return fraction, cx

def get_frame(camera, max_grab=10, time_fresh=20):
    for _ in range(max_grab):
        start = time.perf_counter()
        if not camera.grab():
            return None
        end = time.perf_counter()
        elapsed = (end - start) * 1000
        if elapsed >= time_fresh:
            break
    else:
        return None
    success, frame = camera.retrieve()
    if not success:
        return None
    frame = cv2.flip(frame, -1)
    return frame 