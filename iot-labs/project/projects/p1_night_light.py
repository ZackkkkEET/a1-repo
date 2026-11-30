# project.py: 1 · Smart night light.      Board: UNO R4 WiFi or ESP32.
# The lamp (the LED) turns on when the room gets dark.
# The page sets how dark is "dark", and how wide the safety margin is.
import time
from bench import Board, Link

board = Board()
link = Link(title="Smart night light", chart="light", line="threshold",
            controls={"threshold": 30, "margin": 5}, board=board)
lamp = False
switches = 0                    # how many times the lamp turned on

try:
    while True:
        light = board.light()
        threshold = link.get("threshold")
        margin = link.get("margin")
        if not lamp and light < threshold - margin:      # clearly dark
            lamp = True
            switches = switches + 1
        elif lamp and light > threshold + margin:        # clearly bright
            lamp = False
        board.led(100 if lamp else 0)
        link.send("light", light)
        link.send("lamp", "ON" if lamp else "OFF")
        link.send("switches", switches)
        time.sleep(0.5)
except KeyboardInterrupt:
    print("stopped")
