LIA IOT -Zack Macdonald & Zachary Lapointe
**Smart night light**

The LED turns on when the room gets dark. A web page HMI shows the light level,
the lamp state, how many times it turned on, the LED brightness, and how long
the lamp has been on. The page sets how dark counts as "dark".

Board: ESP32 DevKit on a Raspberry Pi (USB). Recipe 1 of the Quick Guide.

**Wiring**

| Part | Connections (ESP32) |
| --- | --- |
| Light sensor | 3V3 -> LDR -> middle point -> 10 k -> GND -> GPIO34 |
| LED | GPIO25 -> 330 Ohm -> LED long leg. Short leg -> GND |

**How to run**

Firmware: save `firmware/esp32_main.py` on the ESP32 as `main.py` (Thonny), then close Thonny.

Every terminal starts with:

    cd ~/iot-labs/project
    source .venv/bin/activate

- Terminal A: `python app.py`
- Terminal B: `python project.py`
- Browser: http://localhost:5000/
- Check: `python check.py | tee docs/final.txt`

**What I changed (two changes beyond the starter)**

1. **Dim, do not switch.** The darker it gets, the brighter the LED
   `brightness = (threshold - light) * 4`, kept between 10 and 100. 
2. **Lamp-on time.** Counts the seconds the lamp has been on and shows them
   in a new `on_seconds` tile. Resets to 0 when the lamp turns off.

Settings used: threshold 30, margin 5. Room light about 55, covered 6.5.

**Acceptance table**

| Req | Test | Expected | Observed | Result |
| --- | --- | --- | --- | --- |
| M1 Dark turns it on | Cover the sensor | LED on within 1 s, lamp = ON | light 6.5, lamp ON, LED on | PASS |
| M2 Bright turns it off | Uncover the sensor | LED off within 1 s, lamp = OFF | light 53, lamp OFF, LED off | PASS |
| M3 The page sets the limit | Set threshold 20 above current light | Lamp turns on by itself | Lamp turned on without touching the sensor | PASS |
| M4 No flicker | Cover 10 s, then uncover | switches rises by exactly 1 | switches 3 -> 4 | PASS |
| C1 Dim | Cover halfway, then fully | brightness rises, LED brighter | brightness 40 (half), 100 (full) | PASS |
| C2 Lamp-on time | Cover for 10 s, then uncover | on_seconds counts to about 10, back to 0 | Counted to about 10, back to 0 | PASS |

