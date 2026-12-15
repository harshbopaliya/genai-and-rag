# AI Voice Assistant

A browser-based voice assistant: you speak into the microphone, a FastAPI backend transcribes the audio with OpenAI, asks an OpenAI chat model for a reply, converts the reply to speech, and the browser plays it back.

## Overview

This project connects the three main audio and text steps of a voice assistant: speech-to-text, a language model, and text-to-speech. It shows how a browser can record audio, send it to a backend as a file, and play back audio that the backend returns. The persona is a short, kid-friendly adventure story about AI and humans, set in `prompt.py`. It was built as a learning project, not a production service.

## Features

- Records microphone audio in the browser with the MediaRecorder API (WebM format) and sends it on stop.
- Transcribes the recording with OpenAI `whisper-1`.
- Gets a reply from `gpt-4o-mini` using the system prompt in `prompt.py`.
- Converts the reply to speech with `gpt-4o-mini-tts` (voice `onyx`, with an instruction for an adventurous tone and Indian English accent).
- Shows the transcript as the user's message and the reply as the assistant's message in a chat view.
- Plays the reply audio automatically. The audio is returned base64-encoded and played as `audio/mpeg`.
- Shows an error message in the chat if the request fails.

## How it works

```mermaid
flowchart LR
    Browser[Browser page<br/>index.html and script.js] -->|POST /assistant<br/>WebM audio| API[FastAPI backend<br/>main.py]
    API -->|speech to text| Whisper[OpenAI whisper-1]
    API -->|chat completion<br/>SYSTEM_PROMPT| Chat[OpenAI gpt-4o-mini]
    API -->|text to speech| TTS[OpenAI gpt-4o-mini-tts]
    API -->|transcript, response, audio_base64| Browser
```

1. **Record:** clicking the microphone button starts a `MediaRecorder`. Clicking again stops it.
2. **Send:** the browser posts the audio as `speech.webm` with a `session_id` field to `http://localhost:8000/assistant`.
3. **Transcribe:** the backend saves the upload to a temporary file and sends it to Whisper.
4. **Respond:** the backend calls `gpt-4o-mini` with the system prompt and gets the reply.
5. **Speak:** the backend converts the reply to audio and returns the transcript, the reply and the base64 audio as JSON.
6. **Play:** the browser replaces the placeholder bubble with the transcript, adds the reply, and plays the audio.

## Tech stack

- **Backend**: Python, FastAPI, uvicorn, python-multipart (file uploads)
- **AI**: OpenAI Python SDK (`openai`): Whisper for transcription, `gpt-4o-mini` for chat, `gpt-4o-mini-tts` for speech
- **Config**: python-dotenv
- **Front end**: plain HTML, CSS and JavaScript (no framework), Font Awesome 4.7 icons from a CDN

## Project structure

```
ai-voice-assistant/
├── main.py              # FastAPI app: /assistant endpoint, transcription, chat and speech calls
├── prompt.py            # SYSTEM_PROMPT that sets the story style and content rules
├── index.html           # Chat page with the microphone button
├── script.js            # Records audio, calls the backend and plays the reply
├── requirements.txt     # Python dependencies
├── Documentation.pdf    # Project documentation (PDF)
└── README.md            # This file
```

## Getting started

### Prerequisites

- Python 3
- An OpenAI API key, with access to the models listed above
- A browser with microphone access (the code uses `navigator.mediaDevices.getUserMedia` and `MediaRecorder`)
- An internet connection, for the OpenAI calls and the Font Awesome CDN

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set the API key

The OpenAI client reads `OPENAI_API_KEY` from the environment. `main.py` also calls `load_dotenv()`, so a `.env` file in this folder works too:

```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

This project has no `.env.example` file.

### 3. Start the backend

From this folder:

```bash
uvicorn main:app --reload --port 8000
```

The page calls `http://localhost:8000/assistant`, so keep the port at 8000 or change it in `script.js`.

### 4. Open the page

Serve the folder with any static file server and open `index.html`. For example:

```bash
python -m http.server 5500
```

Then open http://localhost:5500/index.html, allow microphone access, click the microphone button to start recording, and click it again to stop and get a reply.

## Testing

The repository has no automated tests. Check the backend by sending a recording from the page, or by posting a WebM file to `/assistant` with the `file` and `session_id` form fields.

## Results

No measured results are recorded in this project.

## Limitations and caveats

- **The transcript is not sent to the model.** `getAIResponse()` sends only the system prompt. The model never sees what the user said, so the reply does not respond to the question. It writes a story from the system prompt alone.
- The `session_id` form field is accepted but not used. The page always sends `demo-session`.
- Each request is independent. There is no conversation memory.
- The `/assistant` endpoint has no authentication. CORS allows any origin.
- The backend reads the whole upload into memory before saving it to a temporary file.
- Errors are shown as one generic message in the chat. The details are only printed by the browser console.
- `requirements.txt` has no version pins.
- This is a learning project. It is not production-ready.
