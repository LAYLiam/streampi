from gpiozero import Button, LED
import time
import evdev

"""
    To use evdev:
    1. turn on serial input in sudo raspi-config
    2. locate /boot/firmware/config.txt
    3. add dtoverlay=gpio-ir,gpio_pin=22 to the final line (or use whatever pin you want)
    4. sudo reboot
    5. sudo apt install ir-keytable v4l-utils
    6. sudo ir-keytable -s rc1 -p all # this is to be run every time
    7. sudo apt install python3-evdev
    8. sudo ir-keytable
    9. look for 'Name: gpio_ir_recv' (or equiv) and the 'Input device: /dev/input/eventx' section
    10. update the field INPUT_DEVICE_PATH
"""

INPUT_DEVICE_PATH = "/dev/input/event2"
IR_BUFFER_BETWEEN_ACCEPTED_INSTRUCTIONS = 0.25

MIN_HOLD_RESET_S = 10
MAX_HOLD_RESET_S = 15

TV_CMD = '0x59'
HDMI1_CMD = '0x45'

class Gpio:
    def __init__(self):
        self.tv_button = Button(17, bounce_time=0.01)
        self.tv_led = LED(27)
        self.when_tv_button_clicked = None

        self.hdmi_1_button = Button(10, bounce_time=0.01)
        self.hdmi_1_led = LED(9)
        self.when_hdmi_1_button_clicked = None

        self.ir = evdev.InputDevice(INPUT_DEVICE_PATH)
        self.when_last_ir_instruction_received = time.time()
        self.last_ir_instruction_received = ''

    def run(self):
        self.tv_button.when_pressed = self.tv_button_down
        self.tv_button.when_released = self.tv_button_up

        self.hdmi_1_button.when_pressed = self.hdmi_1_button_down
        self.hdmi_1_button.when_released = self.hdmi_1_button_up

        for event in self.ir.read_loop():
            if event.type == evdev.ecodes.EV_MSC and event.code == evdev.ecodes.MSC_SCAN:
                if time.time() - self.when_last_ir_instruction_received >= IR_BUFFER_BETWEEN_ACCEPTED_INSTRUCTIONS:
                    value = str(hex(event.value))

                    if value == TV_CMD:
                        self.blink(1, self.tv_led)
                        self.to_tv()

                    elif value == HDMI1_CMD:
                        self.blink(1, self.hdmi_1_led)
                        self.to_hdmi_1()

                self.when_last_ir_instruction_received = time.time()

    def blink(self, n_blinks: int, led: LED, wait: float = 0.1):
        for _ in range(n_blinks):
            led.on()
            time.sleep(wait)
            led.off()
            time.sleep(wait)

    def tv_button_down(self):
        self.when_tv_button_clicked = time.time()
        self.blink(1, self.tv_led)

    def hdmi_1_button_down(self):
        self.when_hdmi_1_button_clicked = time.time()
        self.blink(1, self.hdmi_1_led)

    def tv_button_up(self):
        if self.when_tv_button_clicked:
            t_since_clicked = time.time() - self.when_tv_button_clicked
            if (t_since_clicked >= 10) and (t_since_clicked < 15):
                # start recording new action
                self.blink(3, self.tv_led)
            self.when_tv_button_clicked = None

    def hdmi_1_button_up(self):
        if self.when_hdmi_1_button_clicked:
            t_since_clicked = time.time() - self.when_hdmi_1_button_clicked
            if (t_since_clicked >= 3) and (t_since_clicked < 15):
                # start recording new action
                self.blink(3, self.hdmi_1_led)               
            self.when_hdmi_1_button_clicked = None     

    def to_tv(self):
        pass

    def to_hdmi_1(self):
        pass     

if __name__ == "__main__":
    gpio = Gpio()
    gpio.run()