#!/usr/bin/env python3
"""
Transcription via the ChatGPT backend API.
"""

import os
import sys
import time

import requests

API_URL = "https://chatgpt.com/backend-api/transcribe"
SESSION_URL = "https://chatgpt.com/api/auth/session"
SESSION_COOKIE = "__Secure-next-auth.session-token"
HEADERS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".request-header.txt"
)


def load_headers(headers_file: str) -> tuple[dict[str, str], dict[str, str]]:
    """Load headers from request-header.txt."""
    if not os.path.exists(headers_file):
        return {}, {}

    with open(headers_file, "r") as f:
        lines = [line.rstrip() for line in f if line.strip()]

    headers = {}
    cookies = {}

    for i in range(0, len(lines) - 1, 2):
        name = lines[i].strip()
        value = lines[i + 1].strip()

        name_lower = name.lower()
        if name_lower == "cookie":
            for pair in value.split(";"):
                pair = pair.strip()
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    cookies[k.strip()] = v.strip()
        elif name_lower in ("content-length", "content-type"):
            continue
        else:
            headers[name] = value

    return headers, cookies


def refresh_token(headers_file: str) -> bool:
    """Trade the session cookie for a new Bearer token and save both."""
    headers, cookies = load_headers(headers_file)
    headers = {k: v for k, v in headers.items() if k.lower() != "authorization"}
    try:
        response = requests.get(
            SESSION_URL, headers=headers, cookies=cookies, timeout=30
        )
        token = response.json().get("accessToken")
    except (requests.RequestException, ValueError) as e:
        print(f"Token refresh failed: {e}")
        return False
    if not token:
        print(f"Token refresh failed ({response.status_code}): no accessToken")
        return False

    new_cookies = {c.name: c.value for c in response.cookies}
    # The session is split into numbered cookies, and the count can change.
    if any(name.startswith(SESSION_COOKIE) for name in new_cookies):
        cookies = {k: v for k, v in cookies.items() if not k.startswith(SESSION_COOKIE)}
    cookies |= new_cookies

    with open(headers_file, "r") as f:
        lines = [line.strip() for line in f if line.strip()]
    for i in range(0, len(lines) - 1, 2):
        name = lines[i].lower()
        if name == "authorization":
            lines[i + 1] = f"Bearer {token}"
        elif name == "cookie":
            lines[i + 1] = "; ".join(f"{k}={v}" for k, v in cookies.items())

    # Replaced in one step, so a crash cannot leave a half-written login.
    tmp_file = headers_file + ".tmp"
    with open(os.open(tmp_file, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(tmp_file, headers_file)
    return True


def get_content_type(filepath: str) -> str:
    """Guess audio MIME type from file extension."""
    ext = os.path.splitext(filepath)[1].lower()
    mime_map = {
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".webm": "audio/webm",
        ".ogg": "audio/ogg",
        ".m4a": "audio/mp4",
        ".mp4": "audio/mp4",
        ".flac": "audio/flac",
    }
    return mime_map.get(ext, "audio/mpeg")


def transcribe_api(audio_path: str, max_retries: int = 5) -> dict:
    """Try transcribing via ChatGPT API with retries."""
    if not os.path.exists(HEADERS_FILE):
        return {"error": "Headers file not found"}

    headers, cookies = load_headers(HEADERS_FILE)
    content_type = get_content_type(audio_path)
    filename = os.path.basename(audio_path)
    refreshed = False

    for attempt in range(max_retries):
        try:
            print(f"API Attempt {attempt + 1}/{max_retries}...")
            with open(audio_path, "rb") as f:
                files = {"file": (filename, f, content_type)}
                response = requests.post(
                    API_URL,
                    headers=headers,
                    cookies=cookies,
                    files=files,
                    timeout=60,
                )

            if response.status_code == 200:
                return response.json()

            if response.status_code == 401:
                if not refreshed and refresh_token(HEADERS_FILE):
                    refreshed = True
                    headers, cookies = load_headers(HEADERS_FILE)
                    continue
                return {"error": "Login expired, update .request-header.txt"}

            print(f"API error ({response.status_code}): {response.text}")
        except Exception as e:
            print(f"API request failed: {e}")

        if attempt < max_retries - 1:
            time.sleep(1)

    return {"error": "API failed after all retries"}


def transcribe(audio_path: str) -> dict:
    """Main transcription entry point."""
    if not os.path.exists(audio_path):
        return {"error": f"Audio file not found: {audio_path}"}

    return transcribe_api(audio_path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python3 {sys.argv[0]} <audio_file>")
        sys.exit(1)

    result = transcribe(sys.argv[1])
    if "error" in result:
        print(f"Error: {result['error']}")
    else:
        print(result["text"])
