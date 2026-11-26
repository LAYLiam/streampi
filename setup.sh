sudo apt update
sudo apt install chromium-browser -y
DISPLAY=:0 chromium-browser --kiosk --noerrdialogs --disable-infobars http://localhost:3000

sudo apt-get install libcec-dev cec-utils

sudo apt install git -y
sudo git clone "https://github.com/LAYLiam/streampi.git"