# project.py: 3 · Light logger with alarm.   Board: UNO R4 WiFi or ESP32.
# Writes the light level to data/log.csv, keeps the lowest, highest and mean,
# and raises an alarm (LED on) when the light leaves the range set on the page.
import os
import time
from bench import Board, Link

board = Board()
link = Link(title="Light logger", chart="light", line="low",
            controls={"low": 20, "high": 80, "period": 2},
            buttons=["reset"], board=board)
os.makedirs("data", exist_ok=True)
samples = 0
mean = 0.0
lowest = 100.0
highest = 0.0
alarms = 0
in_alarm = False
next_log = time.time()

try:
    while True:
        light = board.light()
        if link.clicked("reset"):
            samples, mean, lowest, highest, alarms = 0, 0.0, 100.0, 0.0, 0
        if time.time() >= next_log:                      # time for a new sample
            next_log = time.time() + max(0.5, link.get("period"))
            samples = samples + 1
            mean = mean + (light - mean) / samples       # running mean
            lowest = min(lowest, light)
            highest = max(highest, light)
            with open("data/log.csv", "a") as f:
                f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')},{light}\n")
        alarm = light < link.get("low") or light > link.get("high")
        if alarm and not in_alarm:
            alarms = alarms + 1                          # count each new alarm once
        in_alarm = alarm
        board.led(100 if alarm else 0)
        link.send("light", light)
        link.send("mean", round(mean, 1))
        link.send("lowest", lowest)
        link.send("highest", highest)
        link.send("samples", samples)
        link.send("alarm", "YES" if alarm else "no")
        link.send("alarms", alarms)
        time.sleep(0.5)
except KeyboardInterrupt:
    print("stopped")
