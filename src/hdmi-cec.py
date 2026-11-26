import cec
import os
from dotenv import load_dotenv
load_dotenv()

cec.init()

HDMI_PORT = os.getenv("HDMI_PORT", b'\x10\x00')

def to_tv():
    destination = cec.CECDEVICE_TV  
    opcode = 0x0D  
    parameters = b''
    cec.transmit(destination, opcode, parameters)

def to_hdmi_1():
    destination = cec.CECDEVICE_BROADCAST
    opcode = 0x80 
    current_address = b'\x00\x00'
    hdmi_1_address  = b'\x10\x00' # 1.0.0.0
    parameters = current_address + hdmi_1_address
    cec.transmit(destination, opcode, parameters)