from motor import move, stop
from vision import analyze, get_frame
import cv2
import time
from classify import classify_all, labels
import display
from gpiozero import Button
switch = Button(17, pull_up=True)

DRY_RUN = False
SHOW_VIEW = True        # live view: open http://<pi-ip-address>:8000 in the laptop browser
RECORD_FILE = time.strftime("run_%Y%m%d_%H%M%S")   # folder of frames for the demo video, new folder each run; None to turn off

def steer_from_cx(cx, center, deadzone):
    if cx > center + deadzone:
        return 1
    if cx < center -deadzone:
        return -1
    else:
        return 0

#steer: -1 = left, 0 = straight, 1 = right
#drive: 1 = forward, -1 = backward, 0 = stop
def do_move(steer, drive, duration):
    if DRY_RUN:
        print(f"move steer {steer} drive {drive} for {duration}s")
        time.sleep(duration)
    else:
        move(steer,drive,duration)

LEAVE_BACK_STEPS = 3 #using short pulses how many back steps it can take
MAX_LEAVE_STEPS = 20 # MAX limit of how many backward steps it can take
SEEN_FRACTION = 0.012
CLOSE_FRACTION = 0.12
SLOW_FRACTION = 0.08
GONE_FRACTION = 0.012
TARGET_PLANTS = 1 # how much plants it should check before stopping
CONFIRM_COUNT = 3
CENTER = 320 #center of the graph
DEADZONE = 64
PULSE_FAR = 0.5
PULSE_NEAR = 0.25
MAX_SEARCH_STEPS = 40 #total steps the robot can take before finding an plant
state = "SEARCH" #which state the robot is in it
seen_count = 0
MAX_APPROACH_STEPS = 30
# peak stop: if the plant suddenly looks smaller, the leaves have gone above the camera
PEAK_MIN = 0.04        # only use the peak stop once the plant has looked at least this big
PEAK_DROP = 0.6        # 'smaller' means below 60% of the biggest (averaged) size seen
PEAK_FRAMES = 3        # how many smaller frames in a row before stopping
PEAK_MIN_STEPS = 3     # always drive at least this many approach steps before the peak stop can trigger
best_fraction = 0
drop_count = 0
recent = []            # last 3 fractions, averaged so one jumpy frame does not count
step_count = 0
lost_count = 0
LOST_LIMIT = 3
plants_done = 0
last_fraction = 0
last_cx = None
fraction = 0
cx = 0
def open_camera():
    cam = cv2.VideoCapture(0, cv2.CAP_V4L2)
    cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))  # compressed: less USB load
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return cam

camera = open_camera() #set it up the camera
camera_fails = 0
if SHOW_VIEW:
    display.setup(window=False, stream_port=8000, record_path=RECORD_FILE)
try:
    while True:
        if not switch.is_pressed:
            stop()
            print("paused, switch off")
            time.sleep(0.2)
            continue
        frame = get_frame(camera)
        if frame is None:
            stop()
            camera_fails += 1
            print(f"Camera did not work ({camera_fails})")
            if camera_fails >= 2:
                print("reopening camera")
                camera.release()
                time.sleep(1)
                camera = open_camera()
                camera_fails = 0
            time.sleep(0.2)
            continue
        camera_fails = 0
        result = analyze(frame)
        if result is None:
            seen_count = 0
            fraction  = 0
            cx = None
            print("no plant detected")
            
        else:
            fraction, cx = result
            seen_count += 1
            last_fraction = fraction
            last_cx = cx

        print(f"fraction {fraction:.3f} | state {state} | cx {cx} | seen count {seen_count}")
        if SHOW_VIEW:
            display.draw_live(frame, state, fraction, cx, CENTER, DEADZONE,
                              SEEN_FRACTION, SLOW_FRACTION, CLOSE_FRACTION,
                              plants_done, TARGET_PLANTS)

        if state == "SEARCH":
            if seen_count >= CONFIRM_COUNT and fraction >= SEEN_FRACTION:
                state = "APPROACH"
                step_count = 0
                lost_count = 0
                best_fraction = 0
                drop_count = 0
                recent = []
                print("plant confirmed")
            elif seen_count > 0 and fraction >= SEEN_FRACTION:
                pass
            else:
                if step_count >= MAX_SEARCH_STEPS :
                    print("search gave up")
                    stop()
                    break
                if (step_count // 5) % 2 == 0:
                    do_move(1,1,PULSE_FAR)
                else:
                    do_move(-1,1,PULSE_FAR)
                step_count += 1
        elif state == "APPROACH":
            if cx is None:
                lost_count += 1
                if lost_count >= LOST_LIMIT:
                    print("lost plant")
                    state ="SEARCH"
                    step_count = 0
                    lost_count = 0
                    seen_count = 0
            else:
                lost_count = 0
                # remember the biggest the plant has looked, and count frames where it shrinks
                recent.append(fraction)
                recent = recent[-3:]
                smooth = sum(recent) / len(recent)
                if smooth > best_fraction:
                    best_fraction = smooth
                    drop_count = 0
                elif step_count >= PEAK_MIN_STEPS and best_fraction >= PEAK_MIN and smooth < best_fraction * PEAK_DROP:
                    drop_count += 1
                else:
                    drop_count = 0
                if fraction >= CLOSE_FRACTION:
                    stop()
                    print("reached plants")
                    state = "CAPTURE"
                    step_count = 0
                elif drop_count >= PEAK_FRAMES:
                    # too close: leaves are above the camera, so back up a little and take the photo
                    stop()
                    print(f"plant shrank (best {best_fraction:.3f}, now {smooth:.3f}), backing up")
                    do_move(0, -1, PULSE_NEAR)
                    do_move(0, -1, PULSE_NEAR)
                    state = "CAPTURE"
                    step_count = 0
                else:
                    steer = steer_from_cx(cx,CENTER,DEADZONE)
                    if fraction >= SLOW_FRACTION:
                        pulse = PULSE_NEAR
                    else:
                        pulse = PULSE_FAR
                    do_move(steer, 1, pulse)
                    step_count += 1
                    if step_count >= MAX_APPROACH_STEPS:
                        print("approach gave up")
                        stop()
                        break
        elif state == "CAPTURE":
            stop()
            time.sleep(0.5)
            photo = get_frame(camera)
            if photo is None:
                continue
            plants_done += 1
            cv2.imwrite(f"plant_{plants_done}.jpg",photo)
            start = time.perf_counter()
            label, score, all_scores = classify_all(photo)
            end = time.perf_counter()
            print(f"plant_{plants_done}: {label} ({score:.2f}) it took {(end - start):.2f}s")
            if SHOW_VIEW:
                display.draw_result(photo, label, all_scores, labels, plants_done,
                                    end - start, hold=3.0)
            print(f"saved plant_{plants_done}.jpg ")
            if plants_done >= TARGET_PLANTS:
                print(f"Target {TARGET_PLANTS} achieved")
                break
            else:
                state = "LEAVE"
                step_count = 0
        elif state == "LEAVE":
            if step_count >= MAX_LEAVE_STEPS:
                print("leave gave up")
                stop()
                break
            if step_count < LEAVE_BACK_STEPS:
                    do_move(-1,-1,PULSE_NEAR)
                    step_count += 1
            elif fraction < GONE_FRACTION:
                print("left plant")
                state = "SEARCH"
                step_count = 0
                seen_count = 0
                lost_count = 0
                last_cx = None
                last_fraction = 0
            else:
                do_move(1,1,PULSE_FAR)
                step_count += 1
            
except KeyboardInterrupt:
    pass

finally: # cleans up the end of camera and motor
    stop()
    camera.release()
    if SHOW_VIEW:
        display.close()
    print("Shutting down")