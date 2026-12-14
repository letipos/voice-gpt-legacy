# Voice-GPT — An early experiment in conversational voice AI

Originally built in March 2023, Voice-GPT explores how speech recognition, large language models and speech synthesis can be combined into a simple conversational interface.

Lightly refreshed in December 2026 to maintain compatibility with modern libraries while preserving the original experimental concept.

![Voice-GPT interface in its idle state](docs/screenshot.png)

*The interface as generated from the running app (idle state, rendered in a dark-mode browser).*

## Historical context

The first version was written in the early days of generative AI APIs. It used the legacy `openai.Completion` API with `text-davinci-003`, recorded audio from the server's microphone via PyAudio, and spoke answers through the local system voice. The 2026 refresh keeps that pipeline and replaces the parts that no longer work:

- The deprecated Completions call was migrated to the current OpenAI Python SDK (Responses API), and the model is now configurable.
- The Gradio UI was updated to the current major version (6.x) and now records from the browser microphone instead of PyAudio.
- Spoken replies are played back in the browser instead of through the server's speakers.
- The previously hardcoded API key was replaced by an environment variable.

## Features

- Record a voice message in the browser microphone widget.
- Speech-to-text via the free Google web speech endpoint (through `SpeechRecognition`).
- Replies from a configurable OpenAI model, with the full conversation sent as context on every turn.
- Spoken replies via the local system voice (`pyttsx3`), played back in the browser.
- Text conversation history and a button to clear it.
- Basic error handling for a missing API key, failed speech recognition, failed API requests and failed text-to-speech.

## Architecture

```mermaid
flowchart LR
    A[Browser microphone] --> B[Gradio UI]
    B --> C[SpeechRecognition<br/>Google web speech]
    C --> D[OpenAI Responses API]
    D --> E[pyttsx3<br/>local system voice]
    E --> B
```

## Technology stack

| Purpose | Library |
| --- | --- |
| UI | [Gradio](https://www.gradio.app/) 6 |
| Language model | [OpenAI Python SDK](https://github.com/openai/openai-python) (Responses API) |
| Speech recognition | [SpeechRecognition](https://pypi.org/project/SpeechRecognition/) |
| Text-to-speech | [pyttsx3](https://pypi.org/project/pyttsx3/) |
| Configuration | [python-dotenv](https://pypi.org/project/python-dotenv/) |

## Installation

Requires Python 3.10 or newer (tested with 3.12).

```bash
git clone https://github.com/letipos/Voice-GPT.git
cd Voice-GPT
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Additional system packages:

- **macOS:** `ffmpeg` (`brew install ffmpeg`). `pyttsx3` writes AIFF on macOS, which Gradio converts to WAV for the browser.
- **Linux:** `espeak-ng` for `pyttsx3` (for example `sudo apt install espeak-ng`).
- **Windows:** no additional packages expected; not tested.

## Configuration

Copy the example file and add your own OpenAI API key:

```bash
cp .env.example .env
```

| Variable | Required | Description |
| --- | --- | --- |
| `OPENAI_API_KEY` | yes | Your OpenAI API key. |
| `OPENAI_MODEL` | no | Model used for replies. Defaults to `gpt-6-luna`; any model available to your account can be used. |

`.env` is git-ignored. Never commit real keys.

## Usage

```bash
python chatbot.py
```

Open the printed local URL (by default `http://127.0.0.1:7860`), allow microphone access, click **Record**, speak, and click **Stop**. The transcribed message and the model's answer appear in the conversation, and the answer is played back automatically. Use **Clear conversation** to start over.

## Known limitations

- **Privacy:** recorded audio is sent to Google's web speech endpoint for transcription, and the conversation text is sent to OpenAI. Do not use it for sensitive content.
- The Google web speech endpoint is an unofficial, keyless service with no availability guarantee, and recognition is hard-coded to English.
- The system voice quality depends on the operating system, and the app is local only (it binds to `127.0.0.1`).
- Replies are generated after the full recording ends; there is no streaming or interruption.
- The conversation lives only in the browser session and is not persisted.
- No automated test suite and no authentication — this is an experiment, not a production application.

## License

[MIT](LICENSE)
