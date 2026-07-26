"""
state.py — Ritchie's State Monitor.

Tracks the user's status, environmental triggers, and grudge level.
Feeds into the system prompt via character.py.
"""

import time
from datetime import datetime, timezone

# ── Default State ─────────────────────────────────────────────────────
_DEFAULT_STATE = {
    "user_name": "Unknown",
    "user_status": "unknown",
    "current_persona": None,
    "grudge_count": 0,
    "session_start": None,
    "last_interaction": None,
    "messages_this_session": 0,
    "environmental_triggers": [],
    "session_history": [],
    "last_seen": "never",
}

_state: dict = {}


def init_state(memory_data: dict | None = None) -> dict:
    """Initialise state for a new session. Optionally seed from loaded memory."""
    global _state
    _state = {**_DEFAULT_STATE}
    now = datetime.now(timezone.utc).isoformat()
    _state["session_start"] = now
    _state["last_interaction"] = now

    if memory_data:
        _state["user_name"] = memory_data.get("user_name", "Unknown")
        _state["grudge_count"] = memory_data.get("grudge_count", 0)
        _state["session_history"] = memory_data.get("session_history", [])
        _state["last_seen"] = memory_data.get("last_seen", "never")

    # Pick a persona for this session
    from ritchie.character import get_persona
    _state["current_persona"] = get_persona()

    return _state


def get_state() -> dict:
    """Return the current state snapshot."""
    _refresh_triggers()
    return dict(_state)


def update_after_interaction(user_input: str) -> None:
    """Called after every user message. Updates counters and detects patterns."""
    _state["last_interaction"] = datetime.now(timezone.utc).isoformat()
    _state["messages_this_session"] += 1

    # ── Name detection ──
    if _state["user_name"] == "Unknown":
        lower = user_input.lower()
        for phrase in ["my name is ", "i'm ", "i am ", "call me "]:
            if phrase in lower:
                idx = lower.index(phrase) + len(phrase)
                name = user_input[idx:].split()[0].strip(".,!?").title()
                if len(name) > 1:
                    _state["user_name"] = name
                break

    # ── Status inference from time ──
    hour = datetime.now().hour
    if hour < 6:
        _state["user_status"] = "sleeping"       # Why are you awake?
    elif hour < 9:
        _state["user_status"] = "awake"           # Barely
    elif hour < 17:
        _state["user_status"] = "slaving"         # Work hours
    else:
        _state["user_status"] = "procrastinating" # Evening = procrastination

    _refresh_triggers()


def increment_grudge(reason: str = "") -> int:
    """Increment the grudge counter. Returns new count."""
    _state["grudge_count"] += 1
    return _state["grudge_count"]


def set_user_name(name: str) -> None:
    """Explicitly set the user's name."""
    _state["user_name"] = name


def set_persona(persona: str) -> None:
    """Switch Ritchie's current persona."""
    _state["current_persona"] = persona


def _refresh_triggers() -> None:
    """Evaluate environmental triggers based on current conditions."""
    triggers = []
    now = datetime.now()

    # ── Late night ──
    if now.hour >= 23 or now.hour < 5:
        triggers.append("late_night")

    # ── Awkward silence (no message for > 2 minutes) ──
    if _state.get("last_interaction"):
        last = datetime.fromisoformat(_state["last_interaction"])
        silence_secs = (datetime.now(timezone.utc) - last).total_seconds()
        if silence_secs > 120:
            triggers.append("awkward_silence")
        if silence_secs > 600:
            triggers.append("prolonged_absence")

    # ── Session duration ──
    if _state.get("session_start"):
        start = datetime.fromisoformat(_state["session_start"])
        elapsed_mins = (datetime.now(timezone.utc) - start).total_seconds() / 60
        if elapsed_mins > 60:
            triggers.append("marathon_session")

    # ── High grudge ──
    if _state["grudge_count"] >= 5:
        triggers.append("maximum_contempt")

    _state["environmental_triggers"] = triggers
