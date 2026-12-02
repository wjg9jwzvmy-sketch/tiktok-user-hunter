import json
import re
import time
from flask import Flask, jsonify, request, send_from_directory
import requests

app = Flask(__name__, static_folder="static")
SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Accept-Language": "en-US,en;q=0.9",
})

NOT_FOUND_CODES = {10202, 10221}

def inspect_username(username):
    url = f"https://www.tiktok.com/@{username}"
    try:
        response = SESSION.get(url, timeout=15)
        if response.status_code in (403, 429, 503):
            return "unknown", f"TikTok returned HTTP {response.status_code}"
        html = response.text
        match = re.search(
            r'<script[^>]+id=["\\']__UNIVERSAL_DATA_FOR_REHYDRATION__["\\'][^>]*>(.*?)</script>',
            html, re.S
        )
        if not match:
            return "unknown", "TikTok did not provide readable profile data"
        data = json.loads(match.group(1))
        scope = data.get("__DEFAULT_SCOPE__", {})
        detail = scope.get("webapp.user-detail", {})
        user_info = detail.get("userInfo")
        if isinstance(user_info, dict) and isinstance(user_info.get("user"), dict):
            return "taken", "TikTok profile data found"
        code = detail.get("statusCode")
        if code in NOT_FOUND_CODES:
            return "not_found", "TikTok reports that this profile was not found"
        return "unknown", f"Unrecognized TikTok response (statusCode={code})"
    except requests.RequestException as exc:
        return "unknown", f"Network error: {type(exc).__name__}"
    except (ValueError, TypeError, AttributeError):
        return "unknown", "TikTok response could not be interpreted"

def check_one(username):
    first, reason = inspect_username(username)
    if first == "taken":
        return {"username": username, "status": "taken", "reason": reason}
    if first != "not_found":
        return {"username": username, "status": "unknown", "reason": reason}

    # Re-check a possible free username. Never call it available after one response.
    time.sleep(1.2)
    second, reason2 = inspect_username(username)
    if second == "not_found":
        return {
            "username": username,
            "status": "available",
            "reason": "TikTok returned not-found twice; final confirmation is in the TikTok app"
        }
    if second == "taken":
        return {"username": username, "status": "taken", "reason": "Second check found a profile"}
    return {"username": username, "status": "unknown", "reason": f"Second check inconclusive: {reason2}"}

@app.get("/")
def home():
    return send_from_directory("static", "index.html")

@app.post("/api/check")
def api_check():
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip().lstrip("@").lower()
    if not re.fullmatch(r"[a-z0-9]{3}", username):
        return jsonify({"error": "Enter exactly 3 English letters/numbers."}), 400
    return jsonify(check_one(username))

@app.post("/api/batch")
def api_batch():
    payload = request.get_json(silent=True) or {}
    names = payload.get("usernames", [])
    if not isinstance(names, list) or len(names) > 10:
        return jsonify({"error": "Send up to 10 usernames per batch."}), 400
    cleaned = []
    for item in names:
        name = str(item).strip().lstrip("@").lower()
        if re.fullmatch(r"[a-z0-9]{3}", name) and name not in cleaned:
            cleaned.append(name)
    results = []
    for name in cleaned:
        results.append(check_one(name))
        time.sleep(1.2)
    return jsonify({"results": results})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
