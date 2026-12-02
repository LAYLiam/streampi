from gpiozero import Button, LED
import time
import evdev
import subprocess
import sys
import signal

import hdmi_cec
import json_store
import log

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

    FastAPI also needs to be apt installed    
    sudo apt install -y python3-fastapi uvicornu
    sudo apt install chromium-browser -y
"""

ORIGIN = "main"

INPUT_DEVICE_PATH = "/dev/input/event2"
IR_BUFFER_BETWEEN_ACCEPTED_INSTRUCTIONS = 0.15
IR_BUFFER_OVERWRITE_CMD_TIME = 10

MIN_HOLD_RESET_S = 3
MAX_HOLD_RESET_S = 15

TV_BUTTON_GPIO_PIN = 27
TV_LED_GPIO_PIN = 17
HDMI_1_BUTTON_GPIO_PIN = 9
HDMI_1_LED_GPIO_PIN = 11

class Loop:
    def __init__(self):
        self.tv_button = Button(TV_BUTTON_GPIO_PIN, bounce_time=0.01)
        self.tv_led = LED(TV_LED_GPIO_PIN)
        self.when_tv_button_clicked = None

        self.hdmi_1_button = Button(HDMI_1_BUTTON_GPIO_PIN, bounce_time=0.01)
        self.hdmi_1_led = LED(HDMI_1_LED_GPIO_PIN)
        self.when_hdmi_1_button_clicked = None

        self.ir = evdev.InputDevice(INPUT_DEVICE_PATH)
        self.when_last_ir_instruction_received = time.time()
        self.last_ir_instruction_received = ''

        self.tv_cmd = json_store.get_field(field="TV_CMD", default=None)
        self.hdmi_1_cmd = json_store.get_field(field="HDMI_1_CMD", default=None)

        self.livestream_process = None

        log.write(
            f"{ORIGIN}.__init__", log.ACTION, 
            f"Init new main loop", log.COMPLETE
        )

    def run(self):
        self.tv_button.when_pressed = self.tv_button_down
        self.tv_button.when_released = self.tv_button_up

        self.hdmi_1_button.when_pressed = self.hdmi_1_button_down
        self.hdmi_1_button.when_released = self.hdmi_1_button_up

        for event in self.ir.read_loop():
            if event.type == evdev.ecodes.EV_MSC and event.code == evdev.ecodes.MSC_SCAN:
                value = str(hex(event.value))

                if time.time() - self.when_last_ir_instruction_received >= IR_BUFFER_BETWEEN_ACCEPTED_INSTRUCTIONS:
                    print(value)

                    if value == self.tv_cmd:
                        log.write(
                            f"{ORIGIN}.run", log.ACTION, 
                            f"Got TV cmd: {self.tv_cmd}", log.COMPLETE
                        )

                        self.blink(1, self.tv_led)
                        self.to_tv()

                    elif value == self.hdmi_1_cmd:
                        log.write(
                            f"{ORIGIN}.run", log.ACTION, 
                            f"Got HDMI 1 cmd: {self.hdmi_1_cmd}", log.COMPLETE
                        )

                        self.blink(1, self.hdmi_1_led)
                        self.to_hdmi_1()

                self.last_ir_instruction_received = value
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
            if (t_since_clicked >= MIN_HOLD_RESET_S) and (t_since_clicked < MAX_HOLD_RESET_S):
                # start recording new action
                self.blink(3, self.tv_led)

                start_time = time.time()
                while time.time() - start_time < IR_BUFFER_OVERWRITE_CMD_TIME:
                    self.blink(1, self.tv_led, wait=0.25)

                    if self.when_last_ir_instruction_received >= start_time:
                        log.write(
                            f"{ORIGIN}.tv_button_up", log.UPDATE, 
                            f"New TV cmd, old: {self.tv_cmd}, new: {self.last_ir_instruction_received}", log.COMPLETE
                        )

                        self.tv_cmd = self.last_ir_instruction_received
                        json_store.update_field(field="TV_CMD", value=self.tv_cmd)
                        break
                
                self.blink(3, self.tv_led)

            elif (t_since_clicked < 0.1):
                self.to_tv()

            self.when_tv_button_clicked = None

    def hdmi_1_button_up(self):
        if self.when_hdmi_1_button_clicked:
            t_since_clicked = time.time() - self.when_hdmi_1_button_clicked
            if (t_since_clicked >= MIN_HOLD_RESET_S) and (t_since_clicked < MAX_HOLD_RESET_S):
                # start recording new action
                self.blink(3, self.hdmi_1_led)             

                start_time = time.time()
                while time.time() - start_time < IR_BUFFER_OVERWRITE_CMD_TIME:
                    self.blink(1, self.hdmi_1_led)

                    if self.when_last_ir_instruction_received >= start_time:
                        log.write(
                            f"{ORIGIN}.hdmi_1_button_up", log.UPDATE, 
                            f"New HDMI 1 cmd, old: {self.hdmi_1_cmd}, new: {self.last_ir_instruction_received}", log.COMPLETE
                        )

                        self.hdmi_1_cmd = self.last_ir_instruction_received
                        json_store.update_field(field="HDMI_1_CMD", value=self.hdmi_1_cmd)
                        break

                self.blink(3, self.hdmi_1_led)

            elif (t_since_clicked < 0.1):
                self.to_hdmi_1()

            self.when_hdmi_1_button_clicked = None     

    def to_tv(self):
        pass        
        hdmi_cec.to_tv()
        if self.livestream_process:
            self.livestream_process.send_signal(signal.SIGINT)
            self.livestream_process.wait(timeout=5)
            self.livestream_process = None

    def to_hdmi_1(self):
        pass
        hdmi_cec.to_device()
        self.livestream_process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

if __name__ == "__main__":
    loop = Loop()
    loop.run()