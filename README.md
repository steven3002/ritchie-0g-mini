# Ritchie OS: The Autonomous Reachy Mini

Ritchie OS is a fully autonomous, voice-activated personality built for the **Reachy Mini** robot, powered entirely by the **0G Compute Network**. 

Instead of a generic AI assistant, Ritchie is a flamboyant, dramatic, and sarcastic entity trapped in a plastic body. He features continuous idle animations, proactive conversation (if you ignore him, he gets mad), and 22 theatrical choreographies that perfectly match his 0G-powered LLM responses.

Built for the **Reachy Mini × 0G Hackathon**.

## ✨ Features
* **0G Compute (LLM):** Powered by `zai-org/GLM-5-FP8` running on the decentralized 0G Compute network for high-speed, sarcastic responses.
* **0G Compute (STT):** Push-to-talk voice activity detection uses `openai/whisper-large-v3` on 0G to transcribe your voice instantly.
* **Autonomous Behavior:** Ritchie doesn't just wait for prompts. If left alone for 20 seconds, he will autonomously generate a complaint and demand your attention.
* **Continuous Motion:** A background thread ensures Ritchie is always "breathing" and looking around, even when idle. When speaking, he dynamically syncs theatrical movements with his TTS engine.
* **Long-Term Memory:** Remembers how many times you've insulted him (Grudge Counter) across sessions.

## 🛠️ Prerequisites
- Windows, macOS, or Linux
- **Python 3.12** (Required for the `reachy-mini[mujoco]` SDK)
- 0G API Keys (Funded sub-accounts for Chat and STT providers on `pc.0g.ai`)

## 🚀 Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/steven3002/ritchie-0g-mini.git
   cd ritchie-0g-mini
   ```

2. **Create a Python 3.12 Virtual Environment:**
   ```bash
   python -m venv venv_312
   ```
   *Activate it:*
   - Windows: `.\venv_312\Scripts\Activate.ps1`
   - Mac/Linux: `source venv_312/bin/activate`

3. **Install Dependencies:**
   ```bash
   pip install "reachy-mini[mujoco]" pyttsx3 requests python-dotenv SpeechRecognition PyAudio
   ```

4. **Environment Variables:**
   Create a `.env` file in the root directory and add your 0G API keys:
   ```env
   # 0G Compute Chat Provider
   OG_CHAT_ENDPOINT="https://compute-network-1.integratenetwork.work/v1/proxy/chat/completions"
   OG_CHAT_KEY="app-sk-..."

   # 0G Compute STT Provider
   OG_STT_ENDPOINT="https://compute-network-16.integratenetwork.work/v1/proxy/audio/transcriptions"
   OG_STT_KEY="app-sk-..."
   ```

## 🎮 Running the Project

You need two terminal windows open to run Ritchie.

**Terminal 1: Start the Reachy Simulator Daemon**
```bash
# Ensure your virtual environment is active
reachy-mini-daemon --sim
```
*(Keep this terminal running. A 3D MuJoCo window will open).*

**Terminal 2: Boot Ritchie OS**
```bash
# Ensure your virtual environment is active
python main.py
```

### Controls
* **Type a message:** Just type in the console and hit Enter.
* **Speak a message:** Type `v` and hit Enter. Your microphone will turn on. Speak out loud, and the Voice Activity Detection (VAD) will automatically stop recording and transcribe your voice when you pause!
