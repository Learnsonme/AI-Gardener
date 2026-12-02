# 3. Raspberry Pi setup

[← Back to README](../README.md)

## Install

1. Flash **Raspberry Pi OS (64-bit)** with Raspberry Pi Imager. In the imager's settings, set your username, Wi-Fi and **enable SSH**.
2. Connect over SSH (VS Code's Remote-SSH extension is very handy: you can edit files on the Pi directly).
3. Install the packages:
   ```bash
   sudo apt update
   sudo apt install -y python3-opencv python3-numpy python3-gpiozero python3-lgpio ffmpeg
   ```
4. Copy the `robot/` folder to the Pi, for example to `~/AI-Gardener/robot`.

## First tests (wheels in the air!)

Put the rover on a box so the wheels can't touch anything.

```bash
cd ~/AI-Gardener/robot
python3 test_forward.py 1.0
```
The drive wheels should spin forward for 1 second. If they spin backward, swap the drive motor wires.

Then try the full program **without motors**: set `DRY_RUN = True` at the top of `main.py`. It prints the moves instead of driving, so you can test everything at your desk by moving a plant in front of the camera.

```bash
python3 main.py
```

## Live view

`main.py` serves a live view of what the robot sees. On a laptop on the same Wi-Fi, open:
```
http://<pi-ip-address>:8000
```
Find the Pi's IP with `hostname -I`. In VS Code you can also forward port 8000 (Ports tab) and open `http://localhost:8000`.

## Recordings

Every run saves its frames into a new folder, for example `run_20261127_114239/`. Saving frame by frame means nothing is lost if the power is cut. Turn a run into a video:
```bash
ffmpeg -framerate 10 -i run_20261127_114239/frame_%05d.jpg -c:v libx264 -pix_fmt yuv420p run.mp4
```
Use `-framerate 5` to play it slower.

## Start automatically at boot

Copy `robot/gardener.service`, change `YOUR_USERNAME` and the path inside it, then:

```bash
sudo cp gardener.service /etc/systemd/system/gardener.service
sudo systemctl daemon-reload
sudo systemctl enable gardener
sudo systemctl start gardener
```

Useful commands:
```bash
systemctl status gardener          # is it running?
journalctl -u gardener -b          # everything it printed since boot
sudo systemctl stop gardener       # stop it (do this before running main.py by hand!)
sudo systemctl disable gardener    # stop it starting at boot
```

With the start switch, the rover waits safely at boot until you flip the switch on.

## Using it outside (no home Wi-Fi)

Save your phone's hotspot as a second network, so the Pi joins it automatically when home Wi-Fi isn't there:
```bash
sudo nmcli connection add type wifi con-name hotspot ifname wlan0 ssid "YourHotspotName" wifi-sec.key-mgmt wpa-psk wifi-sec.psk "yourpassword" connection.autoconnect yes
```
On an iPhone, turn on "Maximize Compatibility" and avoid apostrophes in the hotspot name. Connect your laptop to the same hotspot to use SSH and the live view outside.

Next: [Tuning plant detection →](04-tuning-plant-detection.md)
