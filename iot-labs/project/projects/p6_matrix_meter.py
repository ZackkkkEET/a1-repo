# project.py: 6 · Matrix light meter.     Board: UNO R4 WiFi only.
# The board's own LED matrix shows the light level as a bar, 12 columns wide.
# When it gets darker than the limit set on the page, the bar blinks.
import time
from bench import Board, Link

board = Board()
link = Link(title="Matrix light meter", chart="light", line="alarm_below",
            controls={"alarm_below": 20}, buttons=["reset_peak"], board=board)
peak = 0.0
blink = False

try:
    while True:
        light = board.light()
        if link.clicked("reset_peak"):
            peak = 0.0
        peak = max(peak, light)
        dark = light < link.get("alarm_below")
        blink = not blink
        if dark and blink:
            board.matrix(-1)                             # dark: bar off every other turn
        else:
            board.matrix(light)                          # the bar
        link.send("light", light)
        link.send("columns", round(round(light) * 12 / 100))   # what the board lights
        link.send("peak", peak)
        link.send("alarm", "DARK" if dark else "no")
        time.sleep(0.5)
except KeyboardInterrupt:
    print("stopped")
