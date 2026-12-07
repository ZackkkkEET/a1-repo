# project.py: 1 - Smart night light + 2 changes:
#   Change 1: Dim, do not switch (darker = brighter LED)
#   Change 2: Lamp-on time (seconds the lamp has been on, sent as on_seconds)
import time
from bench import Board, Link

board = Board()
link = Link(title="Smart night light", chart="light", line="threshold",
            controls={"threshold": 36, "margin": 4}, board=board)
lamp = False
switches = 0                 # how many times the lamp turned on
on_since = 0                 # time when the lamp last turned on

try:
    while True:
        light = board.light()
        threshold = link.get("threshold")
        margin = link.get("margin")
        if not lamp and light < threshold - margin:      # clearly dark
            lamp = True
            switches = switches + 1
            on_since = time.time()                       # start the timer
        elif lamp and light > threshold + margin:        # clearly bright
            lamp = False

        # Change 1: the darker it is, the brighter the lamp
        if lamp:
            brightness = max(10, min(100, (threshold - light) * 4))
        else:
            brightness = 0
        board.led(brightness)

        # Change 2: seconds the lamp has been on (0 when it is off)
        if lamp:
            on_seconds = int(time.time() - on_since)
        else:
            on_seconds = 0

        link.send("light", light)
        link.send("lamp", "ON" if lamp else "OFF")
        link.send("switches", switches)
        link.send("brightness", round(brightness))
        link.send("on_seconds", on_seconds)
        time.sleep(0.5)
except KeyboardInterrupt:
    print("stopped")
