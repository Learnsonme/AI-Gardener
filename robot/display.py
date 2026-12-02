"""
display.py - on-screen view of what the AI Gardener is doing.

Shows the live camera with:
  - the detected plant outlined, its centre (cx) and the steering deadzone
  - the current state (SEARCH / APPROACH / CAPTURE / LEAVE) and plants checked
  - a bar showing how much of the view the plant fills, with the
    SEEN / SLOW / CLOSE lines the robot uses to decide what to do
  - the LAB mask (what the robot "sees") in the corner
After each capture it shows the photo with the network's answer and the
score for all three classes.

How to see it (the Pi has no monitor):
  - STREAM: the Pi serves the view as a web page. On your laptop (same Wi-Fi)
    open  http://<pi-ip-address>:8000  in the browser.
  - RECORD: saves everything to a video file (handy for the demo video).
  - WINDOW: a normal OpenCV window, only if a screen is attached.
Call display.setup(...) once at the start of main.py.
"""
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import cv2
import numpy as np
from vision import make_mask

# colours are BGR
GREEN = (60, 200, 60)
YELLOW = (0, 200, 255)
RED = (60, 60, 230)
WHITE = (255, 255, 255)
GREY = (90, 90, 90)
BLACK = (0, 0, 0)

STATE_COLOURS = {
    "SEARCH": (255, 170, 0),
    "APPROACH": (0, 200, 255),
    "CAPTURE": (60, 200, 60),
    "LEAVE": (200, 120, 255),
}
CLASS_COLOURS = {"healthy": (50, 130, 40), "wilted": (150, 90, 40), "yellowing": (40, 120, 230)}

WINDOW = "AI Gardener"
_frame_count = 0
_use_window = False
_record_path = None
_latest_jpg = None          # newest picture for the web stream
_lock = threading.Lock()


class _StreamHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
        self.end_headers()
        last = None
        try:
            while True:
                with _lock:
                    jpg = _latest_jpg
                if jpg is not None and jpg is not last:
                    self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n")
                    last = jpg
                time.sleep(0.05)
        except (BrokenPipeError, ConnectionResetError):
            pass                     # the browser tab was closed

    def log_message(self, *args):
        pass                         # keep the terminal clean


def setup(window=False, stream_port=8000, record_path=None):
    """window: show an OpenCV window (needs a screen).
    stream_port: web stream port, or None for no stream.
    record_path: FOLDER to save every frame as a JPG, or None.
    (Frames are saved one by one, so nothing is lost if the power is cut.
    Turn the folder into a video afterwards.)"""
    global _use_window, _record_path
    _use_window = window
    _record_path = record_path
    if record_path:
        os.makedirs(record_path, exist_ok=True)
        print(f"Recording frames to folder: {record_path}")
    if stream_port:
        server = ThreadingHTTPServer(("0.0.0.0", stream_port), _StreamHandler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        print(f"Live view: open http://<pi-ip-address>:{stream_port} on your laptop")


def _text(img, text, pos, scale=0.6, colour=WHITE, thick=1):
    # dark box behind the text so it is readable on any background
    (tw, th), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thick)
    x, y = pos
    cv2.rectangle(img, (x - 3, y - th - 4), (x + tw + 3, y + base + 1), BLACK, -1)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, colour, thick, cv2.LINE_AA)


def _show(img):
    global _frame_count, _latest_jpg
    ok, jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 80])
    if ok:
        if _record_path:
            with open(os.path.join(_record_path, f"frame_{_frame_count:05d}.jpg"), "wb") as f:
                f.write(jpg.tobytes())
            _frame_count += 1
        with _lock:
            _latest_jpg = jpg.tobytes()
    if _use_window:
        cv2.imshow(WINDOW, img)
        cv2.waitKey(1)


def draw_live(frame, state, fraction, cx, center, deadzone, seen, slow, close,
              plants_done, target):
    """Draw the live view. Call this once per loop in main.py."""
    view = frame.copy()
    h, w = view.shape[:2]
    mask = make_mask(frame)

    # steering deadzone: if cx is inside the band, the robot drives straight
    band = view.copy()
    cv2.rectangle(band, (int(center - deadzone), 0), (int(center + deadzone), h), WHITE, -1)
    view = cv2.addWeighted(band, 0.12, view, 0.88, 0)
    cv2.line(view, (int(center), 0), (int(center), h), WHITE, 1)

    # outline the biggest green blob (the plant)
    blobs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if blobs and cx is not None:
        biggest = max(blobs, key=cv2.contourArea)
        cv2.drawContours(view, [biggest], -1, GREEN, 2)
        x, y, bw, bh = cv2.boundingRect(biggest)
        cv2.rectangle(view, (x, y), (x + bw, y + bh), GREEN, 1)
        cv2.line(view, (int(cx), 0), (int(cx), h), YELLOW, 2)
        if cx > center + deadzone:
            turn = "turn RIGHT"
        elif cx < center - deadzone:
            turn = "turn LEFT"
        else:
            turn = "straight"
        _text(view, f"plant  cx={int(cx)}  {turn}", (x, max(y - 8, 20)), 0.55, GREEN)
    else:
        _text(view, "no plant in view", (10, 60), 0.6, RED)

    # top bar: state and progress
    cv2.rectangle(view, (0, 0), (w, 34), BLACK, -1)
    colour = STATE_COLOURS.get(state, WHITE)
    _text(view, f"STATE: {state}", (10, 24), 0.7, colour, 2)
    _text(view, f"plants checked {plants_done}/{target}", (w - 230, 24), 0.6)

    # bottom bar: how much of the view the plant fills
    bar_x, bar_y, bar_w, bar_h = 10, h - 30, w - 20, 16
    max_frac = close * 1.5
    cv2.rectangle(view, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), GREY, -1)
    filled = int(bar_w * min(fraction / max_frac, 1.0))
    fill_colour = GREEN if fraction >= close else (YELLOW if fraction >= slow else WHITE)
    cv2.rectangle(view, (bar_x, bar_y), (bar_x + filled, bar_y + bar_h), fill_colour, -1)
    for value, name in ((seen, "SEEN"), (slow, "SLOW"), (close, "CLOSE")):
        lx = bar_x + int(bar_w * value / max_frac)
        cv2.line(view, (lx, bar_y - 4), (lx, bar_y + bar_h + 2), RED, 2)
        _text(view, name, (lx - 18, bar_y - 8), 0.4)
    _text(view, f"plant fills {fraction * 100:.1f}% of view", (bar_x, bar_y - 24), 0.5)

    # what the robot "sees": the LAB mask, small, top right
    small = cv2.resize(mask, (w // 4, h // 4))
    small = cv2.cvtColor(small, cv2.COLOR_GRAY2BGR)
    cv2.rectangle(small, (0, 0), (small.shape[1] - 1, small.shape[0] - 1), WHITE, 1)
    view[40:40 + small.shape[0], w - small.shape[1] - 10:w - 10] = small
    _text(view, "LAB mask", (w - small.shape[1] - 10, 40 + small.shape[0] + 16), 0.45)

    _show(view)


def draw_result(photo, label, scores, labels, plant_number, seconds, hold=3.0):
    """Show the captured photo with the network's answer for `hold` seconds."""
    view = photo.copy()
    h, w = view.shape[:2]
    colour = CLASS_COLOURS.get(label, WHITE)

    cv2.rectangle(view, (0, 0), (w, 44), colour, -1)
    _text(view, f"Plant {plant_number}: {label.upper()}", (10, 31), 0.9, WHITE, 2)
    _text(view, f"classified in {seconds:.2f}s on the Pi", (w - 250, 28), 0.5)

    # one bar per class with its score
    panel_y = h - 20 - 30 * len(labels)
    cv2.rectangle(view, (0, panel_y - 10), (w, h), BLACK, -1)
    for i, name in enumerate(labels):
        score = float(np.ravel(scores)[i])
        y = panel_y + 30 * i
        _text(view, f"{name:<10}", (10, y + 15), 0.55)
        bar_x, bar_w = 120, w - 220
        cv2.rectangle(view, (bar_x, y), (bar_x + bar_w, y + 18), GREY, -1)
        cv2.rectangle(view, (bar_x, y), (bar_x + int(bar_w * min(score, 1.0)), y + 18),
                      CLASS_COLOURS.get(name, WHITE), -1)
        _text(view, f"{score:.2f}", (bar_x + bar_w + 10, y + 15), 0.55)

    frames = max(1, int(hold * 10))
    for _ in range(frames):          # hold the result on screen (and in the recording)
        _show(view)
        time.sleep(0.1)


def close():
    if _record_path:
        print(f"Saved {_frame_count} frames in {_record_path}")
    if _use_window:
        cv2.destroyAllWindows()
