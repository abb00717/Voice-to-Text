# Voice-To-Text

A highly efficient voice-to-text tool based on the ChatGPT Web API, specifically designed for Linux (GNOME) environments. It enables a seamless "Record -> Transcribe -> Polish (optional) -> Beautify -> Copy to Clipboard" workflow with a simple hotkey toggle.

## Prerequisites

This project uses [uv](https://github.com/astral-sh/uv) for Python environment and dependency management.

### 1. Install System Dependencies

Ensure your system has `portaudio` (for recording) and `wl-clipboard` (for clipboard operations on Wayland) installed:

```bash
# For Debian/Ubuntu
sudo apt install libportaudio2 libportaudiocpp0 portaudio19-dev wl-clipboard
```

### 2. Configure API Headers

To call the ChatGPT transcription API, you need to manually capture the Request Headers after logging in:

1. Open your browser and log in to [ChatGPT](https://chatgpt.com).
2. Open Developer Tools (F12) and go to the **Network** tab.
3. Record a short voice command on the page to trigger the `transcribe` API.
4. Find the `transcribe` request and copy its **Request Headers** (excluding headers starting with `:`).
5. Create a file named `.request-header.txt` in the project root. You can use the provided template as a reference, ensuring it includes required fields like `Authorization` and `Cookie`.
6. Run `chmod 600 .request-header.txt`. The file holds your login token, so other accounts should not be able to read it.

### 3. Install Python Dependencies

```bash
uv sync
```

### 4. Polish Transcripts with an LLM (Optional)

With an [OpenCode Go](https://opencode.ai/docs/go/) API key, `deepseek-v4.1-flash` removes filler words and fixes misheard words before the text is copied. Every transcript is then sent to OpenCode.

1. In the OpenCode settings, open **Privacy** and select **Global** under Regions. The model is not available in the default regions.
2. Save the API key as `.opencode-key` in the project root.
3. Run `chmod 600 .opencode-key`.

Delete `.opencode-key` to turn polishing off.

## Usage

### Run Directly

```bash
uv run src/main.py
```

- **First Run**: Starts recording; a notification will appear.
- **Second Run**: Stops recording; the system begins transcription and beautification.
- **Completion**: The result is automatically saved to `output/<timestamp>.txt` and copied to your clipboard. If it was polished, the original transcript is kept at `output/<timestamp>.raw.txt`.
- **Failure**: The audio stays at `output/<timestamp>.wav`. Run `uv run src/transcribe.py output/<timestamp>.wav` to try again and print the text. An expired token is refreshed automatically with the session cookie. If the notification says the login expired, capture the headers again first. If only polishing fails, a notification says why and the unpolished transcript is used.

### Recommended: Bind to GNOME Hotkey

It is recommended to bind `uv run /path/to/Voice-To-Text/src/main.py` to a system shortcut (e.g., `Ctrl + Alt + T`) for the smoothest experience.

## Project Structure

- `src/main.py`: Main script for toggling recording states and orchestration.
- `src/transcribe.py`: Handles communication with the ChatGPT API.
- `src/polish.py`: Optional transcript cleanup through OpenCode Go.
- `src/beautify.py`: Logic for text beautification and punctuation correction.
- `src/record.py`: Underlying recording implementation.
- `output/`: Transcription results, plus the audio of recordings that failed.