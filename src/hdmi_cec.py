import subprocess
import os
import src.log as log

ORIGIN = "hdmi-cec"
HDMI_PORT = os.getenv("HDMI_PORT", b'\x10\x00')

def cec_transmit(command):
    cmd = f"echo '{command}' | cec-client -s -d 1"
    subprocess.run(cmd, shell=True, check=True)

def to_tv():
    log.write(
        origin=f"{ORIGIN}.to_tv",
        catergory=log.ACTION, 
        message=f"Switching source to tv...", 
        status=log.IN_PROGRESS
    )

    try:
        destination = cec.CECDEVICE_TV  
        opcode = 0x0D  
        parameters = b''
        cec_transmit(destination, opcode, parameters)

        log.write(
            origin=f"{ORIGIN}.to_tv",
            catergory=log.ACTION, 
            message=f"Switch source to tv complete", 
            status=log.COMPLETE
        )

    except Exception as e:
        log.write(
            origin=f"{ORIGIN}.to_tv",
            catergory=log.ACTION, 
            message=f"Switch source to tv error: {e}", 
            status=log.FAILED
        )

def to_hdmi_1():
    log.write(
        origin=f"{ORIGIN}.to_hdmi_1",
        catergory=log.ACTION, 
        message=f"Switching source to HDMI 1...", 
        status=log.IN_PROGRESS
    )

    try:
        destination = cec.CECDEVICE_BROADCAST
        opcode = 0x80 
        current_address = b'\x00\x00'
        hdmi_1_address  = b'\x10\x00' # 1.0.0.0
        parameters = current_address + hdmi_1_address
        cec.transmit(destination, opcode, parameters)

        log.write(
            origin=f"{ORIGIN}.to_hdmi_1",
            catergory=log.ACTION, 
            message=f"Switch source to HDMI 1 complete", 
            status=log.COMPLETE
        )

    except Exception as e:
        log.write(
            origin=f"{ORIGIN}.to_hdmi_1",
            catergory=log.ACTION, 
            message=f"Switch source to HDMI 1 error: {e}", 
            status=log.FAILED
        )