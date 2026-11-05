"""Translate read-aloud passages; never expose provider failures as English audio."""
import json
from functools import lru_cache
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from flask import Blueprint, jsonify, request

voice_bp = Blueprint("voice", __name__)


@lru_cache(maxsize=512)
def translate_passage(text, target):
    # This public endpoint needs internet and may be unavailable or rate limited.
    query = urlencode({"client": "gtx", "sl": "auto", "tl": target,
                       "dt": "t", "q": text})
    upstream = Request("https://translate.googleapis.com/translate_a/single?" + query,
                       headers={"User-Agent": "CyberMaster/1.0"})
    with urlopen(upstream, timeout=12) as response:
        data = json.loads(response.read(131072).decode("utf-8"))
    translated = "".join(part[0] for part in data[0] if part and part[0])
    if not translated.strip():
        raise ValueError("Empty translation")
    return translated


@voice_bp.post("/api/voice/translate")
def translate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="A JSON object is required."), 400
    text, target = data.get("text"), data.get("target")
    if not isinstance(text, str) or not text.strip() or len(text) > 2000:
        return jsonify(error="Provide between 1 and 2000 characters."), 400
    if target not in {"kn", "hi", "ta", "te", "en"}:
        return jsonify(error="Unsupported language."), 400
    try:
        return jsonify(text=translate_passage(text, target), language=target)
    except Exception:
        return jsonify(error="Translation is unavailable. Check the internet connection and try again."), 503
