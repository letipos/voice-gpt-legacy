"""Voice-GPT: speak to a language model and hear the answer.

Pipeline: microphone -> speech recognition -> OpenAI model -> text-to-speech.
"""

import logging
import os
import sys
import tempfile

# Opt out of Gradio usage analytics unless the user has set it explicitly.
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

import gradio as gr
import pyttsx3
import speech_recognition as sr
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("voice-gpt")

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
MAX_OUTPUT_TOKENS = 600
INSTRUCTIONS = (
    "You are a friendly AI assistant created by OpenAI, talking with a human by voice. "
    "Keep answers short and conversational, since they will be read aloud."
)
# pyttsx3 writes AIFF on macOS and WAV elsewhere; Gradio converts AIFF to WAV for the browser.
AUDIO_SUFFIX = ".aiff" if sys.platform == "darwin" else ".wav"

THEME = gr.themes.Base(
    primary_hue="indigo",
    neutral_hue="slate",
    radius_size="lg",
    font=["ui-sans-serif", "system-ui", "sans-serif"],
)


def transcribe_audio_to_text(filename):
    """Transcribe a WAV file with Google's free web speech API. Returns None if unintelligible."""
    recognizer = sr.Recognizer()
    with sr.AudioFile(filename) as source:
        audio = recognizer.record(source)
    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return None


def message_text(content):
    """Gradio may hand back message content as a list of text blocks; flatten it to a string."""
    if isinstance(content, str):
        return content
    return "".join(block.get("text", "") for block in content)


def generate_response(history):
    """Ask the configured OpenAI model for the next reply, given the full chat history."""
    response = OpenAI().responses.create(
        model=MODEL,
        instructions=INSTRUCTIONS,
        input=[{"role": m["role"], "content": message_text(m["content"])} for m in history],
        max_output_tokens=MAX_OUTPUT_TOKENS,
    )
    return response.output_text.strip()


def speak_text(text):
    """Synthesize text with the local system voice and return the path of the audio file."""
    with tempfile.NamedTemporaryFile(suffix=AUDIO_SUFFIX, delete=False) as f:
        path = f.name
    engine = pyttsx3.init()
    engine.save_to_file(text, path)
    engine.runAndWait()
    return path


def respond(audio_path, history):
    """Handle one voice turn: transcribe, generate a reply, synthesize it."""
    history = history or []
    if audio_path is None:
        return history, None, None

    try:
        text = transcribe_audio_to_text(audio_path)
    except (sr.RequestError, OSError, ValueError):
        log.exception("Speech recognition failed")
        raise gr.Error("Speech recognition failed. Check your internet connection and try again.")
    if not text:
        gr.Warning("I couldn't understand that. Please try again.")
        return history, None, None

    history = history + [{"role": "user", "content": text}]
    try:
        reply = generate_response(history)
    except OpenAIError:
        log.exception("OpenAI request failed")
        raise gr.Error("The language model request failed. Check your API key, model name and quota.")
    history = history + [{"role": "assistant", "content": reply}]

    try:
        speech = speak_text(reply)
    except Exception:
        log.exception("Text-to-speech failed")
        gr.Warning("Text-to-speech failed; showing the text reply only.")
        speech = None
    return history, speech, None


def build_demo():
    with gr.Blocks(title="Voice-GPT") as demo:
        gr.Markdown(
            "# Voice-GPT\n"
            "An early experiment in conversational voice AI. "
            "Record a message, and the assistant answers in text and speech."
        )
        chatbot = gr.Chatbot(label="Conversation", height=380)
        mic = gr.Audio(sources=["microphone"], type="filepath", label="Speak")
        reply_audio = gr.Audio(label="Spoken reply", format="wav", autoplay=True, interactive=False)
        clear = gr.Button("Clear conversation")

        mic.stop_recording(respond, [mic, chatbot], [chatbot, reply_audio, mic])
        clear.click(lambda: ([], None, None), None, [chatbot, reply_audio, mic], queue=False)
    return demo


def main():
    if not os.getenv("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY is not set. Copy .env.example to .env and add your key.")
    build_demo().launch(theme=THEME)


if __name__ == "__main__":
    main()
