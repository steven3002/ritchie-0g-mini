"""
stt.py — 0G Compute Whisper Integration.

Handles recording audio and transcribing via the compute-network-16 API.
"""

import os
import requests
import speech_recognition as sr
from dotenv import load_dotenv

load_dotenv(override=True)

STT_ENDPOINT = os.environ.get("OG_STT_ENDPOINT")
STT_KEY = os.environ.get("OG_STT_KEY")


def transcribe_audio(file_path: str) -> str:
    """
    Send an audio file (e.g. .wav or .ogg) to 0G Compute Whisper model.
    """
    if not STT_ENDPOINT or not STT_KEY:
        raise ValueError("Missing OG_STT_ENDPOINT or OG_STT_KEY in .env")

    headers = {
        "Authorization": f"Bearer {STT_KEY}"
        # Do not set Content-Type manually, requests sets it automatically for multipart/form-data
    }

    with open(file_path, "rb") as audio_file:
        files = {
            "file": (os.path.basename(file_path), audio_file, "audio/wav")
        }
        data = {
            "model": "openai/whisper-large-v3",
            "response_format": "json"
        }
        
        response = requests.post(STT_ENDPOINT, headers=headers, files=files, data=data)

    if response.status_code == 200:
        return response.json().get("text", "").strip()
    else:
        raise RuntimeError(f"0G STT Error {response.status_code}: {response.text}")


def listen_and_transcribe() -> str:
    """
    Records audio from the default microphone using VAD and transcribes it using 0G STT.
    Returns the transcribed text, or empty string if nothing was heard.
    """
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("\n🎤 [Microphone Active - Speak now!]")
        # Briefly adjust for ambient noise
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            # Wait up to 10 seconds for speech to start, cut off after 30 seconds of speech
            audio = r.listen(source, timeout=10, phrase_time_limit=30)
        except sr.WaitTimeoutError:
            print("⏱️ [Timed out waiting for speech]")
            return ""
            
    print("⏳ [Transcribing Voice...]")
    temp_file = "temp_voice.wav"
    with open(temp_file, "wb") as f:
        f.write(audio.get_wav_data())
        
    try:
        text = transcribe_audio(temp_file)
        return text
    except Exception as e:
        print(f"❌ [STT Error]: {e}")
        return ""
    finally:
        if os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass
