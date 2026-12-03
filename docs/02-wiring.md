# 2. Wiring and power

[← Back to README](../README.md)

<p align="center"><img src="images/rover_top.jpg" width="60%"></p>

⚠️ **Lithium cells can deliver a huge current into a short circuit.** Use thick wire, a fuse, and check every connection with a multimeter **before** putting the cells in. Never use crocodile clips or thin jumper wires for motor power: they overheat (one of mine started smoking).

## Power

```
3 × 18650 (series) +  ──► 5 A fuse ──► power switch ──► L298N "12V"
3 × 18650 (series) −  ───────────────────────────────► L298N "GND"
L298N "GND"           ──► Raspberry Pi GND (pin 6)      ← shared ground, required
2 × 18650 (series)    ──► 5 V buck converter (5.1 V) ──► Raspberry Pi   ← Pi has its own power
```

- Put the fuse **as close to the battery as possible**, so every wire after it is protected.
- Use **16–18 AWG** wire for battery and motor wires. Keep them short.
- Check with a multimeter: about **11–12.6 V** across the L298N's 12V and GND with the switch on, and the right polarity.
- Keep the fuse holder and all wires **away from the wheels and steering**. A fuse holder rubbing on a wheel stopped my rover from moving.

**Pi battery:** set the buck converter's output to about **5.1 V** with a multimeter **before** connecting the Pi. Measure again while the Pi boots: if it drops below about 4.9 V, the cells are too low. A 5 V, 3 A power bank also works as a backup (that's what I used in my demo, because both batteries failed at the last minute).

## Motors (L298N)

| L298N | Connect to | Raspberry Pi physical pin |
|---|---|---|
| OUT1, OUT2 | Drive motor (either way round) | |
| OUT3, OUT4 | Steering motor (either way round) | |
| IN1 | GPIO 5 | pin 29 |
| IN2 | GPIO 24 | pin 18 |
| ENA | GPIO 6 | pin 31 |
| IN3 | GPIO 18 | pin 12 |
| IN4 | GPIO 25 | pin 22 |
| ENB | GPIO 23 | pin 16 |

**ENA and ENB:** remove the two small jumper caps. Each ENA/ENB header has **two pins: one is the enable input, the other is 5 V**. With the board powered and the caps off, measure each pin against GND: the one reading about 5 V is the **wrong** one. Connect the GPIO to the other pin.

The motor wires have no + or −: if the rover drives backward when it should go forward, swap the two drive motor wires (or the two steering wires if it steers the wrong way).

## Start/stop switch

| Switch leg | Raspberry Pi |
|---|---|
| One leg | GPIO 17, pin 11 |
| Other leg | GND, pin 9 |

The Pi's internal pull-up resistor is used, so no extra parts are needed. With a 3-leg switch, use the middle leg and one outer leg. **Never** connect the switch to 3.3 V, 5 V or the battery.

`main.py` pauses (motors off) whenever the switch is off. If it's backwards, change `if not switch.is_pressed:` to `if switch.is_pressed:`.

Test the switch on its own:
```bash
python3 -c "from gpiozero import Button; from time import sleep; s=Button(17); [print(s.is_pressed) or sleep(0.5) for _ in range(20)]"
```

## Camera

Plug the USB webcam into a Pi USB port and **tie the cable down**, so it can't be pulled while driving. `ls /dev/video*` should show `/dev/video0`.

## Safe power-on order

1. Pi on (its own 2-cell pack), motor switch **off**.
2. Start the program (or let it auto-start).
3. Motor power **on**, then flip the start switch.
4. To stop: start switch off (or Ctrl+C), then motor power off.

When the program isn't running, the Pi's GPIO pins "float" and the L298N may read them as on, so the motor can run by itself. Always switch motor power off before stopping the program. A 10 kΩ resistor from each IN/EN pin to GND prevents this.

Next: [Raspberry Pi setup →](03-pi-setup.md)
