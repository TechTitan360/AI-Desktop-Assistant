# ai/nlp.py
import re
from typing import Tuple, Dict

def parse_intent(text: str) -> Tuple[str, Dict]:
    """
    Returns (intent_name, params).
    Intents:
      - play_song -> {"query": ...}
      - open_app  -> {"app": ...}
      - search    -> {"query": ...}
      - get_time  -> {}
      - chat      -> {"query": text}
    """
    if not text:
        return "chat", {"query": ""}

    t = text.lower().strip()

    # play song (optional "on spotify")
    m = re.search(r"play (?:the song )?[\"']?(.+?)[\"']?(?: on spotify)?$", t)
    if m:
        return "play_song", {"query": m.group(1).strip()}

    # open / launch / start app
    m = re.search(r"^(?:open|launch|start)\s+(.+)$", t)
    if m:
        return "open_app", {"app": m.group(1).strip()}

    # search for X
    m = re.search(r"^(?:search for|search|find)\s+(.+)$", t)
    if m:
        return "search", {"query": m.group(1).strip()}

    # time ask
    if "time" in t and ("what" in t or "tell" in t):
        return "get_time", {}

    return "chat", {"query": text}
