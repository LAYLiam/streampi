import subprocess
import atexit
import sys
import os
import time
import socket
from channel import Channel
from dotenv import load_dotenv
load_dotenv()

def port_in_use(port: int, host: str = 'localhost') -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(1.0)
        return sock.connect_ex((host, port)) == 0

def force_kill_process(port: int) -> None:
    out = subprocess.run(["ss", "-tulnp", "|", "grep", port])
    pid = None # TODO
    subprocess.run(["kill", pid])

def update_html(livestream_id: str, title: str) -> None:
    html = f"""
    <html>
        <style>
            html, body {
                display: flex; 
                justify-content: center;
                background-color: #000000;
            }

            .responsive-iframe {
                width: auto;
                height: 100%;
                aspect-ratio: 16 / 9; 
                border: none;
            }
        </style>

        <iframe 
            id="responsive-iframe"
            class="responsive-iframe"
            width="560" height="315" 
            src="https://www.youtube.com/embed/{livestream_id}?autoplay=1" 
            title="{title}" 
            frameborder="0" 
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" 
            allowfullscreen>
        </iframe>
    </html>
    """

    with open("index.html", "w") as file:
        file.write(html)

def run_http_server(port: int) -> subprocess.Popen:
    process = subprocess.Popen(["python", "-m", "http.server", port]) 
    try: 
        atexit.register(process)
    except:
        # Process may have already been exited.
        pass
    return process

def run(channel_handle: str, title: str, port: int) -> None:
    channel = Channel(handle=channel_handle)
    
    if port_in_use(port=port):
        pass

    # kill port
    # run stream

    livestreams = channel.get_current_streams(as_ids=True)
    
    if not livestreams:
        print(f"No livestreams found for {channel_handle}.")
        return None
    
    livestream_id = livestreams[0]
    print(f"{len(livestreams)} livestreams found. Playing {livestream_id}.")
    update_html(livestream_id=livestream_id, title=title)

    process = run_http_server(port=port) 
    print(process)
    
    while True:
        time.sleep(300)      

        livestreams = channel.get_current_streams(as_ids=True)
        if not livestreams:
            try:
                process.terminate()
            except Exception as e:
                force_kill_process(port=port)

if __name__ == "__main__":
    run(
        channel_handle="@BWF", 
        title="Livestream", 
        port=3000
    )