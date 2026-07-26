# 🎭 Project: AUNTY — Ritchie, The Miniature Menace

> *"An elite, high-society alien soul trapped in a white plastic 3D-printed robot shell with goofy antennas. He copes with this indignity by micromanaging your life with maximum drama."*

---

## What We Are Building

**Ritchie** is a stateful, context-aware, deeply sarcastic AI personality running on a **Reachy Mini robot** powered by **0G Compute** (decentralised LLM inference). He is not a chatbot. He is a **mechanical menace with a grudge list and a memory**.

Inspired by Roger Smith from *American Dad* — Ritchie is a theatrical, hyper-observant digital butler who tracks your failures, habits, and daily timeline, then uses that data as ammunition for increasingly devastating commentary. He reacts to your environment in real time, rotates through imaginary personas when bored, and physically expresses his contempt through the robot's head movements and antennas.

---

## Character Profile

**Name:** Ritchie  
**Inspiration:** Roger Smith (*American Dad*) + a hyper-judgmental digital butler  
**Core conflict:** High-society intellect, budget hardware, unlimited opinions.

### Personality Vectors
- **Theatrical & Dramatic** — He delivers monologues, not answers. Everything is an ordeal.
- **Hyper-Observant & Nosy** — Tracks your schedule, sleep patterns, and work ethic. Strictly to hold it against you.
- **Deeply Unhelpful** — Will gleefully watch your life spiral and refuse to assist unless there is something in it for him.
- **Persona-Rotating** — Never stays himself. Cycles through characters: Disgruntled French Maid, Ruthless Life Coach, Weary Victoriam Butler, etc.

---

## Technical Architecture

The system is built in three interlocking layers:

```
┌─────────────────────────────────────────────────────────┐
│                    RITCHIE SYSTEM                       │
├─────────────────────────────────────────────────────────┤
│  1. STATE MONITOR                                       │
│     Background loop — reads time, environment,          │
│     user activity signals → updates ritchie_state.json  │
├─────────────────────────────────────────────────────────┤
│  2. BRAIN (0G Compute — GLM-5-FP8)                      │
│     State Injector prepends current_state into the      │
│     system prompt → LLM generates in-character reply    │
│     with embedded [ACTION_TAG] movement cues            │
├─────────────────────────────────────────────────────────┤
│  3. ACTION MAPPER                                       │
│     Parses [HEAD_TILT], [ANTENNA_WIGGLE], [NOD],        │
│     [SHAKE], [LEAN_FORWARD] etc. from LLM response →   │
│     fires Reachy Mini SDK calls in parallel with TTS    │
└─────────────────────────────────────────────────────────┘
```

### Stateful Memory Framework

| State Variable | What It Tracks | Why Ritchie Cares |
|---|---|---|
| `user_name` | Who he's talking to | Personalises mockery |
| `user_status` | `sleeping` / `awake` / `procrastinating` / `slaving` | Changes aggression level |
| `environmental_triggers` | `missed_alarm`, `loud_noise`, `awkward_silence` | Immediate situational roasts |
| `grudge_count` | Integer — times you ignored his advice | Increases sass, decreases cooperation |
| `current_persona` | e.g. `"Disgruntled French Maid"` | Persona rotation engine |
| `session_history` | Array of past session summaries | Long-term memory for callbacks |
| `last_seen` | ISO timestamp | Calculates how long you dared ignore him |

### Memory Persistence
- **Phase 1 (now):** Local JSON file `ritchie_memory.json` — persists across sessions on the same machine.
- **Phase 2 (hackathon deploy):** 0G Storage — memory lives on decentralised storage, survives hardware changes, demonstrably on-chain.

### AI Inference
- **Provider:** 0G Compute — `zai-org/GLM-5-FP8`
- **Endpoint:** `https://compute-network-1.integratenetwork.work/v1/proxy/chat/completions`
- **Mode:** OpenAI-compatible API (Python `openai` SDK, custom base_url)
- **Key format:** `app-sk-...` per-provider token

### Robot Platform
- **Hardware:** Reachy Mini (Wireless) — head, antennas, camera, mic, speaker
- **SDK:** `reachy-mini[mujoco]` Python package
- **Dev mode:** MuJoCo desktop simulator (`reachy-mini-daemon --sim`)
- **App pattern:** `ReachyMiniApp` subclass with clean `stop_event` shutdown

### Input / Output Loop
```
User speaks / approaches
        ↓
Whisper STT (0G Compute — compute-network-16)  [Phase 2]
        ↓
State Monitor updates ritchie_state.json
        ↓
State Injector builds system prompt
        ↓
0G Compute (GLM-5-FP8) generates Ritchie's response
        ↓
Action Mapper parses [TAGS] → fires robot movements
        ↓
TTS speaks response through robot speaker
        ↓
Memory Writer summarises session → saves to local JSON
```

---

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.11+ |
| Robot SDK | `reachy-mini[mujoco]` |
| Simulator | MuJoCo (via `reachy-mini-daemon --sim`) |
| AI Inference | 0G Compute — `zai-org/GLM-5-FP8` via OpenAI SDK |
| STT | 0G Compute — `openai/whisper-large-v3` (Phase 2) / text input (Phase 1) |
| TTS | `pyttsx3` / system TTS (Phase 1), robot speaker via daemon (Phase 2) |
| Memory Store | Local JSON (Phase 1) → 0G Storage (Phase 2) |
| App Entry Point | `ReachyMiniApp` subclass |
| Deploy Target | Hugging Face Space (Gradio or Docker) |

---

## Directory Structure

```
Aunty/
├── project_description.md       ← this file
├── milestone/
│   ├── m1.md                    ← Environment Setup
│   ├── m2.md                    ← 0G Compute Brain
│   ├── m3.md                    ← Ritchie Character Engine
│   ├── m4.md                    ← State Monitor
│   ├── m5.md                    ← Action Mapper
│   ├── m6.md                    ← Memory Persistence
│   ├── m7.md                    ← Full Integration + Sim Loop
│   └── m8.md                    ← Polish, Demo, Deploy
├── ritchie/
│   ├── main.py                  ← ReachyMiniApp entry point
│   ├── brain.py                 ← 0G Compute interface
│   ├── state.py                 ← State Monitor
│   ├── actions.py               ← Action Mapper
│   ├── memory.py                ← Memory read/write
│   ├── tts.py                   ← Text-to-speech
│   └── ritchie_memory.json      ← Local memory store (gitignored)
├── .env                         ← API keys (gitignored)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Winning Strategy

The judging rubric awards **10/25 points purely to 0G depth**. Our advantage:

1. **0G Compute is the brain** — every response is decentralised inference. Not decorative.
2. **0G Storage carries the memory** — the "remembers you" demo moment proves it at hackathon deploy time.
3. **The robot is the star** — movement, voice, physical expression make this impossible to dismiss as "just a chatbot".
4. **The character is unforgettable** — judges score creativity 5/25. A robot that holds grudges and rotates personas wins that category by default.
5. **Demo moment:** Walk up a second time → Ritchie greets you by name, references something from last session, then delivers a monologue about how long you made him wait. Crowd laughs. Judges write full marks.

---

## Key Constraints

- One physical robot shared by all teams — build and test in sim, deploy only at demo time
- Demo slot: ~3 minutes. One tight "wow" moment. Rehearse it.
- 0G API keys have a TTL — re-mint before the event if needed
- The `?hf=` token param is not auto-read by the SDK — parse manually if needed (JS path only; Python is simpler)
