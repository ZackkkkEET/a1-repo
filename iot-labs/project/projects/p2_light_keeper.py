# project.py: 2 · Light keeper.           Board: UNO R4 WiFi or ESP32.
# Keeps the light on the sensor at a target, by adding or subtracting
# a small step of LED brightness twice per second. No formula beyond + and -.
import time
from bench import Board, Link

board = Board()
link = Link(title="Light keeper", chart="light", line="target",
            controls={"target": 60, "step": 5, "band": 3}, board=board)
duty = 0                        # LED brightness, 0 to 100

try:
    while True:
        light = board.light()
        error = link.get("target") - light               # positive: too dark
        if error > link.get("band"):
            duty = duty + link.get("step")               # too dark: add a step
        elif error < -link.get("band"):
            duty = duty - link.get("step")               # too bright: take one away
        duty = max(0, min(100, duty))                    # stay inside 0..100
        board.led(duty)
        link.send("light", light)
        link.send("duty", duty)
        link.send("error", round(error, 1))
        link.send("reach", "MAX" if duty == 100 else "MIN" if duty == 0 else "ok")
        time.sleep(0.5)
except KeyboardInterrupt:
    print("stopped")
