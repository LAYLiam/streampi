import subprocess
import atexit
import src.log as log

ORIGIN = "stream"

def update_html(title: str, livestream_id: str) -> None:
    html = f"""
    <html>
        <style>
            html, body {{
                display: flex; 
                justify-content: center;
                background-color: #000000;
            }}

            .responsive-iframe {{
                width: auto;
                height: 100%;
                aspect-ratio: 16 / 9; 
                border: none;
            }}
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

    log.write(
        origin=f"{ORIGIN}.update_html",
        catergory=log.UPDATE, 
        message=f"Updated html with livestream id: {livestream_id}.", 
        status=log.COMPLETE
    )

def http_server(port: int) -> subprocess.Popen:
    log.write(
        origin=f"{ORIGIN}.http_server",
        catergory=log.UPDATE, 
        message=f"Serving http server over port: {port}.", 
        status=log.RUNNING
    )

    process = subprocess.Popen(["python", "-m", "http.server", port]) 
    atexit.register(process)
    return process

def run(livestream_id: str, title="Livestream", port=3000) -> subprocess.Popen:
    update_html(livestream_id=livestream_id, title=title)
    return http_server(port=port)