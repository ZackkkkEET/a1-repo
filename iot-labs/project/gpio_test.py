# gpio_test.py: checks the Week 4 circuit on the Pi (LED on GPIO17, button on GPIO27).
from gpiozero import LED, Button

led = LED(17)
button = Button(27, bounce_time=0.05)
print("Press the button three times. The LED lights while you hold it.")
for i in range(3):
    button.wait_for_press()
    led.on()
    print("press", i + 1, flush=True)
    button.wait_for_release()
    led.off()
print("GPIO OK")
