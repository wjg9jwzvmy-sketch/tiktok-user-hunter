# TikTok Username Checker (Safari + server)

## What this does
- Mobile-friendly Safari page.
- Generates 3-character names using a-z and 0-9.
- Checks public TikTok profile pages from the server.
- Reports `available` only when TikTok returns a recognized not-found status twice.
- Reports `unknown` on blocks, rate limits, network errors, or unrecognized responses.
- Batch endpoint is limited to 10 names and checks serially.

## Important accuracy note
TikTok does not provide a public official username-availability API. This checker reads public profile-page data and is best-effort. Even a double `not found` result is only "available provisionally": TikTok may reserve names, hold recently released names, or reject a name when saving it. Final confirmation is inside TikTok: Profile > Edit profile > Username > Save.

## Run locally
Python 3.10+ recommended.

```bash
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:8000` on the same device/network.

## Deploy for access from iPhone anywhere
Deploy this folder to a Python web host that supports Flask (for example Render or Railway). Set the start command to:

```bash
gunicorn app:app
```

Add `gunicorn` to requirements if your host requires it:
```text
gunicorn==23.0.0
```
Then open the HTTPS deployment URL in Safari and use Share > Add to Home Screen.

## Responsible use
Do not run high-volume scans. The app limits each batch to 10 names and does not use proxy rotation or anti-blocking techniques. TikTok may change its page format at any time; inconclusive responses stay `unknown`.
