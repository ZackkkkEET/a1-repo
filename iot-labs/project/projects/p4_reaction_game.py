# project.py: 4 · Reaction game.          Board: none. Raspberry Pi GPIO only.
# Press Start on the page. The LED lights after a random wait. Hit the button.
# Wiring (Week 4):  GPIO17 -> 330 Ohm -> LED -> GND      GPIO27 -> button -> GND
import random
import time
from gpiozero import LED, Button
from bench import Link

led = LED(17)
button = Button(27, bounce_time=0.05)
link = Link(title="Reaction game", chart="last_ms",
            controls={"player": "AAA"}, buttons=["start"],
            board="Raspberry Pi GPIO")
best = None
rounds = 0

def say(text):
    link.send("state", text)
    print(text, flush=True)

try:
    while True:
        while not link.clicked("start"):                 # idle: wait for Start
            link.send("state", "press Start on the page")
            time.sleep(0.25)
        say("wait for the light...")
        if button.wait_for_press(timeout=random.uniform(2, 5)):
            say("too early!")                            # pressed before the light
            time.sleep(2)
            continue
        led.on()
        t0 = time.monotonic()
        hit = button.wait_for_press(timeout=3)
        ms = round((time.monotonic() - t0) * 1000)
        led.off()
        if not hit:
            say("too slow (3 s)")
            time.sleep(2)
            continue
        rounds = rounds + 1
        if best is None or ms < best:
            best = ms
            link.send("best_by", link.get("player"))
        link.send("last_ms", ms)
        link.send("best_ms", best)
        link.send("rounds", rounds)
        say(f"{link.get('player')}: {ms} ms")
        time.sleep(2)
except KeyboardInterrupt:
    print("stopped")
