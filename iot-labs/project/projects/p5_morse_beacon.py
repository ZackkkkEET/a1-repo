# project.py: 5 · Morse beacon.           Board: none. Raspberry Pi GPIO only.
# Type a message on the page, press send (or the real button): the LED blinks it.
# Wiring (Week 4):  GPIO17 -> 330 Ohm -> LED -> GND      GPIO27 -> button -> GND
import time
from gpiozero import LED, Button
from bench import Link

MORSE = {"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
         "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
         "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
         "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
         "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---",
         "3": "...--", "4": "....-", "5": ".....", "6": "-....", "7": "--...",
         "8": "---..", "9": "----."}

led = LED(17)
button = Button(27, bounce_time=0.05)
link = Link(title="Morse beacon", controls={"message": "SOS", "wpm": 10},
            buttons=["send"], board="Raspberry Pi GPIO")
sent = 0

def blink(units, dot):
    led.on()
    time.sleep(units * dot)
    led.off()
    time.sleep(dot)                                      # gap inside a letter: 1 dot

try:
    while True:
        link.send("state", "ready")
        link.send("sent", sent)
        if link.clicked("send") or button.is_pressed:
            text = str(link.get("message")).upper()
            dot = 1.2 / max(1, link.get("wpm"))          # seconds per dot
            start = time.monotonic()
            for letter in text:
                link.send("state", f"sending {letter}")
                if letter == " ":
                    time.sleep(4 * dot)                  # gap between words: 7 dots
                for symbol in MORSE.get(letter, ""):
                    blink(1 if symbol == "." else 3, dot)
                time.sleep(2 * dot)                      # gap between letters: 3 dots
            sent = sent + 1
            link.send("seconds", round(time.monotonic() - start, 1))
        time.sleep(0.25)
except KeyboardInterrupt:
    print("stopped")
