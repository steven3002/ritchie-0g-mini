"""
memory.py — Ritchie's long-term memory.

Phase 1: Local JSON file (ritchie_memory.json).
Phase 2: Swap in 0G Storage for hackathon demo.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path

MEMORY_FILE = Path(__file__).parent / "ritchie_memory.json"

_DEFAULT_MEMORY = {
    "user_name": "Unknown",
    "grudge_count": 0,
    "last_seen": "never",
    "session_history": [],
    "facts": [],
}


def load_memory() -> dict:
    """Load memory from disk. Returns defaults if file doesn't exist."""
    if MEMORY_FILE.exists():
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            print(f"[Memory] Loaded: {len(data.get('session_history', []))} past sessions")
            return data
        except (json.JSONDecodeError, IOError) as e:
            print(f"[Memory] Failed to load ({e}), starting fresh")
    return {**_DEFAULT_MEMORY}


def save_memory(memory: dict) -> None:
    """Save memory to disk."""
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(memory, f, indent=2, ensure_ascii=False)
        print(f"[Memory] Saved ({len(memory.get('session_history', []))} sessions)")
    except IOError as e:
        print(f"[Memory] Failed to save: {e}")


def record_session(
    memory: dict,
    summary: str,
    grudge_delta: int,
    persona: str,
    user_name: str = "Unknown",
) -> dict:
    """
    Record a completed session into memory and return updated memory.
    Called at session end before saving.
    """
    now = datetime.now(timezone.utc).isoformat()

    session_entry = {
        "timestamp": now,
        "summary": summary,
        "grudge_delta": grudge_delta,
        "persona": persona,
    }

    memory["session_history"].append(session_entry)

    # Keep max 20 sessions to avoid bloat
    if len(memory["session_history"]) > 20:
        memory["session_history"] = memory["session_history"][-20:]

    memory["last_seen"] = now
    memory["grudge_count"] = memory.get("grudge_count", 0) + grudge_delta

    if user_name != "Unknown":
        memory["user_name"] = user_name

    return memory


def add_fact(memory: dict, fact: str) -> dict:
    """Add a learned fact about the user. Deduplicates."""
    if fact not in memory["facts"]:
        memory["facts"].append(fact)
        # Keep max 30 facts
        if len(memory["facts"]) > 30:
            memory["facts"] = memory["facts"][-30:]
    return memory


def get_session_summaries(memory: dict, n: int = 5) -> list[str]:
    """Get the last N session summaries as plain strings (for state injection)."""
    history = memory.get("session_history", [])
    return [
        f"[{s.get('persona', '?')}] {s['summary']}"
        for s in history[-n:]
    ]


def summarise_session_with_llm(conversation: list[dict], ask_fn) -> str:
    """
    Use the LLM to generate a Ritchie-style session summary.
    ask_fn: the brain.ask function
    """
    # Build a condensed transcript
    lines = []
    for msg in conversation[-10:]:
        role = "User" if msg["role"] == "user" else "Ritchie"
        lines.append(f"{role}: {msg['content'][:150]}")
    transcript = "\n".join(lines)

    summary_prompt = [
        {
            "role": "system",
            "content": (
                "You are Ritchie's memory clerk. Summarise this conversation in 1-2 sentences, "
                "from Ritchie's perspective, focusing on the user's failures, habits, or amusing moments. "
                "Be dramatic and judgmental. Keep it under 200 characters."
            ),
        },
        {
            "role": "user",
            "content": f"Transcript:\n{transcript}\n\nSummarise:",
        },
    ]

    return ask_fn(summary_prompt, max_tokens=100)
