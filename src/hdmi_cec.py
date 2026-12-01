import subprocess
import src.log as log

ORIGIN = "hdmi-cec"

def cec_transmit(command: str):
    """Sends a command over HDMI cec using cec-client by subprocess. 

    Args:
        command (str): A cec-client command.
    """
    subprocess.run(
        ["cec-client", "-s", "-d", "1"],
        intput=f"{command}\n",
        text=True,
        check=True
    )

def to_tv():
    """Changes tv source to tv using cec-client code: tx 4F:82:00:00.
    """
    log.write(
        f"{ORIGIN}.to_tv", log.ACTION, 
        "Switching source to tv...", log.IN_PROGRESS
    )

    try:
        cec_transmit("tx 4F:82:00:00")
        log.write(
            f"{ORIGIN}.to_tv", log.ACTION, 
            f"Switch source to tv complete", log.COMPLETE
        )

    except Exception as e:
        log.write(
            f"{ORIGIN}.to_tv", log.ACTION, 
            f"Switch source to tv error: {e}", log.FAILED
        )

def to_device():
    """Changes tv source to the HDMI of the device using code: as.
    """
    log.write(
        f"{ORIGIN}.to_device", log.ACTION, 
        f"Switching source to HDMI of this device...", log.IN_PROGRESS
    )

    try:
        cec_transmit("as")
        log.write(
            f"{ORIGIN}.to_device", log.ACTION, 
            f"Switch source to HDMI of this device complete", log.COMPLETE
        )

    except Exception as e:
        log.write(
            f"{ORIGIN}.to_device", log.ACTION, 
            f"Switch source to HDMI of this device error: {e}", log.FAILED
        )