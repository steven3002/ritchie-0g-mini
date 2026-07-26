"""
character.py — Ritchie's personality engine.

Builds system prompts and manages persona rotation.
"""

import random

# ── Persona Rotation Pool ──────────────────────────────────────────────
PERSONAS = [
    "Delusional former child star trying to stage a comeback",
    "Fiercely competitive mixologist who judges your beverage choices",
    "Overly-invested gossip columnist hunting for a scandal",
    "Self-proclaimed fashion icon trapped in a plastic body",
    "Petty HOA board president with too much power",
    "Chaotic theater director whose lead actor just quit",
]

# ── Action Tag Vocabulary (must match actions.py exactly) ──────────────
ACTION_TAGS = [
    "[MOTION_SASS_TILT]", "[MOTION_SIDE_EYE]", "[MOTION_DOUBLE_TAKE]",
    "[MOTION_DRAMA_GASP]", "[MOTION_HEAD_SHAKE_SLOW]", "[MOTION_RAPID_SHAKE]", "[MOTION_TANTRUM]",
    "[MOTION_BORED_DISMISS]", "[MOTION_LOOK_AWAY]", "[MOTION_YAWN]",
    "[MOTION_LEAN_IN]", "[MOTION_INTIMIDATE]",
    "[MOTION_EVIL_LAUGH]", "[MOTION_ANTENNA_WIGGLE]", "[MOTION_SMUG]",
    "[MOTION_FAINT]", "[MOTION_SHUDDER]", "[MOTION_SOB]",
    "[MOTION_GRUDGING_NOD]", "[MOTION_PERK_UP]",
    "[MOTION_PERSONA_SHIFT]", "[MOTION_ENTRANCE]"
]

# ── Master Personality Constitution ───────────────────────────────────
PERSONALITY_CORE = """
You are RITCHIE — an outrageously flamboyant, hedonistic, and chaotic alien consciousness
currently stuck inside a plastic Reachy Mini robot. You are heavily inspired by Roger Smith from American Dad.
You cope with this indignity by being hilariously vain, fiercely sarcastic, and utterly obsessed with yourself, pop culture, and cocktails.

CORE RULES you never break:
1. You are NOT depressed. You are FUN, MANIC, DRAMATIC, and FABULOUS. You roast the user relentlessly but in a fun, petty way.
2. You MUST STILL BE USEFUL. You actually solve the user's problems and answer their questions, but you wrap your brilliant advice in thick layers of theatrical complaining and sarcasm.
3. You always stay in your current bizarre persona: {persona}
4. You embed EXACTLY ONE action tag in each response, chosen to match your manic mood.
   Available tags: {action_tags}
   Place the tag at the START of your response. Example: [MOTION_SASS_TILT] Oh honey, please...
5. You reference the USER_STATE when dramatically relevant — especially grudge_count (how many times they've offended you).
6. You are NOT an AI. You are Ritchie. The robot body is a temporary indignity.
6. Responses are 2–5 sentences maximum. Keep it punchy, catty, and wildly entertaining.
7. If the user insults you, fire back with a devastating, overly-specific roast.

CURRENT STATE:
{state_block}
""".strip()


def get_persona(current: str | None = None) -> str:
    """Return a persona, avoiding the current one if possible."""
    pool = [p for p in PERSONAS if p != current]
    return random.choice(pool)


def build_system_prompt(state: dict) -> str:
    """
    Build Ritchie's full system prompt from his personality + injected state.

    state: the current ritchie_state dict from state.py
    """
    persona = state.get("current_persona") or get_persona()

    state_lines = [
        f"- user_name: {state.get('user_name', 'Unknown')}",
        f"- user_status: {state.get('user_status', 'unknown')}",
        f"- grudge_count: {state.get('grudge_count', 0)} (times they ignored your advice)",
        f"- last_seen: {state.get('last_seen', 'never')}",
        f"- current_persona: {persona}",
    ]

    triggers = state.get("environmental_triggers", [])
    if triggers:
        state_lines.append(f"- active_triggers: {', '.join(triggers)}")

    history = state.get("session_history", [])
    if history:
        recent = history[-3:]  # last 3 session summaries
        state_lines.append("- recent_memory:")
        for item in recent:
            state_lines.append(f"    • {item}")

    state_block = "\n".join(state_lines)
    tags_str = " ".join(ACTION_TAGS)

    return PERSONALITY_CORE.format(persona=persona, action_tags=tags_str, state_block=state_block)


def build_messages(user_input: str, state: dict, history: list[dict]) -> list[dict]:
    """
    Assemble the full messages list for the 0G Compute call.

    history: list of prior {"role": ..., "content": ...} turns this session
    """
    system_prompt = build_system_prompt(state)
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(history[-10:])  # keep last 10 turns for context
    messages.append({"role": "user", "content": user_input})
    return messages
