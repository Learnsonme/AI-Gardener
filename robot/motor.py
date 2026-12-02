from time import sleep
from gpiozero import OutputDevice, PWMOutputDevice

# One L298N for both motors
# Main (drive) motor on OUT1/OUT2: IN1, IN2, ENA
# Steering motor on OUT3/OUT4:     IN3, IN4, ENB
IN1 = OutputDevice(5)       # drive
IN2 = OutputDevice(24)      # drive
ENA = PWMOutputDevice(6)    # drive speed
IN3 = OutputDevice(18)      # steering
IN4 = OutputDevice(25)      # steering
ENB = PWMOutputDevice(23)   # steering speed

DRIVE_SPEED = 1.0   # 0.0 to 1.0 (1.0 = full power; 0.7 made the L298N overheat before)
STEER_SPEED = 1.0
ENA.value = DRIVE_SPEED
ENB.value = STEER_SPEED

def stop():
    IN1.off()
    IN2.off()
    IN3.off()
    IN4.off()

#steer: -1 = left, 0 = straight, 1 = right
#drive: 1 = forward, -1 = backward, 0 = stop

def move(steer, drive, duration):
    stop()
    if steer == -1:
        IN3.off()
        IN4.on()
    elif steer == 1:
        IN3.on()
        IN4.off()
    if drive == 1:
        IN1.off()
        IN2.on()
    elif drive == -1:
        IN1.on()
        IN2.off()
    sleep(duration)
    stop()
