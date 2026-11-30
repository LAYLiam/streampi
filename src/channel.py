from __future__ import annotations
from bs4 import BeautifulSoup
import requests
import json
import re
import src.log as log

ORIGIN="channel"

class Channel:
    def __init__(self, handle: str) -> None:
        """Creates a new channel.

        Args:
            handle (str): The youtube @ handle (e.g., @hertfordst).
        """
        self._handle = handle if handle[0] == '@' else f"@{handle}" 

    def get_current_streams(self, as_ids=False) -> list[str]:
        """Gets the livestream urls or ids for all current livestreams on a Youtube channel. 

        Args:
            as_ids (bool, optional): Determines if output is a list of urls or ids (set True). Defaults to False.

        Returns:
            list[str]: A list of livestream urls or ids or an empty list if none exists.
        """
        try:
            log.write(
                origin=f"{ORIGIN}.get_current_streams",
                catergory=log.ACTION, 
                message=f"Searching livestreams for {self._handle}...", 
                status=log.IN_PROGRESS
            )

            streams_endpoint = f"https://www.youtube.com/{self._handle}/streams"
            response = requests.get(streams_endpoint)

            soup = BeautifulSoup(response.text, "html.parser")
            scripts = soup.html.find_all('script')
            
            match = [script for script in scripts if re.search("ytInitialData ", script.text)][0]
            raw_contents = match.contents[0].split("var ytInitialData = ", 1)[1].replace(';', '')

            tabs = json.loads(raw_contents)["contents"]["twoColumnBrowseResultsRenderer"]["tabs"]
            stream_tab = [tab for tab in tabs if re.search(f"/{self._handle}/streams", repr(tab))][0]

            livestreams = stream_tab["tabRenderer"]["content"]["richGridRenderer"]["contents"]
            current_live = [livestream for livestream in livestreams if re.search("'imageName': 'LIVE'", repr(livestream))]

            if len(current_live) < 1: return []

            livestream_details = []

            for livestreams in current_live:
                data = livestreams

                for key in [
                    "richItemRenderer", "content", "lockupViewModel", "contentImage", "thumbnailViewModel", "overlays", 0,
                    "thumbnailBottomOverlayViewModel", "badges", 0, 
                    "thumbnailBadgeViewModel", "animationActivationTargetId"
                ]:
                    data = data[key]

                livestream_details.append(
                    data if as_ids else
                    f"https://www.youtube.com/watch?v={data}"
                )

            log.write(
                origin=f"{ORIGIN}.get_current_streams",
                catergory=log.ACTION, 
                message=f"Search at {self._handle} yeilded: {repr(livestream_details)}", 
                status=log.COMPLETE
            )

            return livestream_details
        
        except Exception as e:
            log.write(
                origin=f"{ORIGIN}.get_current_streams",
                catergory=log.ACTION, 
                message=f"Search at {self._handle} error: {e}", 
                status=log.FAILED
            )