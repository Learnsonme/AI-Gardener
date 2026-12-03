# 1. Parts list

[← Back to README](../README.md)

## What I used

| Part | Notes |
|---|---|
| **Raspberry Pi 4B (4 GB)** | Runs everything: camera, plant detection, CNN, motors |
| **USB webcam** (1080p) | Any UVC webcam works. Mounted at the front, fixed angle |
| **Old RC car chassis** | Mine has a **380-size drive motor (7.4 V)** and a self-centring steering motor. Upcycled from a toy |
| **L298N dual motor driver** | Drives both motors (OUT1/OUT2 = drive, OUT3/OUT4 = steering) |
| **3 × 18650 Li-ion cells + 3-cell holder** | In series: 11.1 V nominal, 12.6 V full. Powers the motors |
| **Inline fuse holder + 5 A fuse** | On the battery + wire, close to the battery |
| **Power switch** | On the battery + wire, after the fuse |
| **Small toggle switch** | Start/stop switch, wired to GPIO 17 |
| **2 × 18650 cells + 2-cell holder** | Separate battery pack for the Pi (7.4 V nominal, 8.4 V full) |
| **5 V buck converter (3 A or more)** | Steps the 2-cell pack down to 5 V for the Pi. Set it to about 5.1 V |
| **16–18 AWG silicone wire** (red + black) | For everything carrying motor current |
| **Dupont jumper wires** (female–female) | Pi pins to the L298N's inputs |
| Cable ties, tape, cardboard | Mounting. Put cardboard under the L298N so its solder points can't touch the chassis |

**Approximate cost:** most parts were upcycled (old RC car, webcam, cells from toys), which saved around 45 BHD.

## What I'd buy differently (read this!)

My biggest problems all came from power. If you're buying new:

- **Use high-drain 18650 cells from a known brand**, all the same model and bought together, for example Samsung 25R, Molicel P26A/P28A, Sony/Murata VTC5/VTC6 or LG HG2. Cheap "9900 mAh" cells sag under load, the motor loses torque, and the runtime is only a few minutes. Buy from a real shop: fakes are common.
- **Use a MOSFET motor driver rated 10 A+ for the drive motor**, for example a Pololu VNH5019 (12 A) or G2 18v17. The L298N wastes 2–4 V as heat and gets hot.
  - ⚠️ A **DRV8871** board did **not** work for my drive motor: these boards have a built-in current limit (often about 2 A), so the motor twitches and stops under load. It's fine for the steering motor.
- **Pi power:** keep the Pi's 2-cell pack well charged (each cell 3.9 V or more). Partly drained cells can't keep the Pi at 5 V while it starts, and it won't boot. Never connect the Pi to the 12 V motor battery directly.

> **Note:** in my demo video the Pi is powered by a power bank. I used a power bank because both batteries failed to work at the last minute, so I had to use an alternative.
- **A temperature-controlled soldering iron** with a chisel tip makes thick battery wire much easier.
- **XT30 connectors** on the battery let you unplug it in one move.

## Tools

Soldering iron, solder and flux, multimeter (very important: check voltages and polarity before connecting anything), wire strippers, heat-shrink tubing or electrical tape, small screwdrivers.

Next: [Wiring and power →](02-wiring.md)
