# streampi
Stream livestream to TV over HDMI-CEC using connected Raspberry Pi 3 A+. 

# Device and image details
- Headerless image
- Raspberry Pi OS Lite (64-bit)
- 16GB storage SD-card

# Automation
1. Orchestration script to start everything
    - Make sure git is installed
    - Make sure git repository is cloned
    - Install python
    - Pip install requirements
1. Make it so the pi scheduled pulls from git
2. Make it so that the pi is checking for IR request
    - If IR request, then run script

# Networking
1. Make it so the pi uses 4G LTE by USB for connection
2. Make it so that the pi can also default to free WIFI (?)

# Scripting
1. Script to use HDMI-CEC
    - Option to turn the TV on
    - Switch the source to HDMI 1
2. Script to check for livestream url
3. Script to take a livestream url and stream it to some output