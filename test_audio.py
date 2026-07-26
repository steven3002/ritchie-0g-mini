import pyttsx3

print("Testing pyttsx3 audio...")
try:
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    print(f"Found {len(voices)} voices.")
    for v in voices:
        print(f" - {v.name}")
    
    print("Attempting to speak...")
    engine.say("Testing audio. One, two, three.")
    engine.runAndWait()
    print("Audio test complete.")
except Exception as e:
    print(f"Audio failed: {e}")
