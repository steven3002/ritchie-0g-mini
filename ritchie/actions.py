"""
actions.py — Action Mapper for Ritchie.

Parses [ACTION_TAG] from Ritchie's LLM output and fires
choreographed Reachy Mini SDK movement sequences.
"""

import re
import time
import threading
import random

try:
    from reachy_mini import ReachyMini
    from reachy_mini.utils import create_head_pose
except ImportError:
    # Fallbacks if running without the SDK
    class ReachyMini:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def goto_target(self, **kwargs): pass
    def create_head_pose(**kwargs): return kwargs

# ── Tag regex ─────────────────────────────────────────────────────────
TAG_PATTERN = re.compile(r"\[(MOTION_[A-Z_]+)\]")

# ── Default pose ──────────────────────────────────────────────────────
REST_HEAD = create_head_pose()
REST_ANTENNAS = [0, 0]

# ── Conversational state ──────────────────────────────────────────────
SPEAKING_EVENT = threading.Event()
ACTION_EVENT = threading.Event()

def idle_animation_loop(mini: ReachyMini):
    """Permanent background thread that executes micro-movements when Ritchie is completely idle."""
    while True:
        if not SPEAKING_EVENT.is_set() and not ACTION_EVENT.is_set():
            try:
                # Very slow, subtle breathing and looking around
                p = random.uniform(-5, 5)
                y = random.uniform(-15, 15)
                a1 = random.uniform(-0.2, 0.2)
                a2 = random.uniform(-0.2, 0.2)
                mini.goto_target(head=create_head_pose(pitch=p, yaw=y, degrees=True), antennas=[a1, a2], duration=1.5)
                time.sleep(1.5)
            except Exception:
                time.sleep(1.0)
        else:
            time.sleep(0.5)



def parse_action(text: str) -> tuple[str, str | None]:
    """
    Extract the first [ACTION_TAG] from text.
    Returns (clean_text, tag_name_or_None).
    """
    tags = TAG_PATTERN.findall(text)
    clean = TAG_PATTERN.sub("", text).strip()
    return clean, tags[0] if tags else None


def execute_action(mini: ReachyMini, tag: str) -> None:
    """Execute a physical action on the robot. Blocking."""
    action_fn = _ACTIONS.get(tag, _default_action)
    try:
        # 1. Fire the theatrical burst
        ACTION_EVENT.set()
        action_fn(mini)
        ACTION_EVENT.clear()
        
        # 2. Continuous conversational movement while TTS plays
        while SPEAKING_EVENT.is_set():
            if tag == "MOTION_FAINT":
                # Faint requires lying motionless but twitching one antenna
                mini.goto_target(antennas=[random.uniform(1.8, 2.0), 2.0], duration=0.6)
                time.sleep(0.6)
            elif tag in ["MOTION_DRAMA_GASP", "MOTION_LEAN_IN"]:
                # Keep head tilted while talking
                p = random.uniform(30, 40) if tag == "MOTION_LEAN_IN" else random.uniform(-30, -20)
                y = random.uniform(-10, 10)
                mini.goto_target(head=create_head_pose(pitch=p, yaw=y, degrees=True), antennas=[random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5)], duration=0.8)
                time.sleep(0.8)
            else:
                # General conversational head bobbing and antenna flicks
                p = random.uniform(-15, 15)
                y = random.uniform(-20, 20)
                r = random.uniform(-10, 10)
                a1 = random.uniform(-0.8, 0.8)
                a2 = random.uniform(-0.8, 0.8)
                mini.goto_target(head=create_head_pose(pitch=p, yaw=y, roll=r, degrees=True), antennas=[a1, a2], duration=0.8)
                time.sleep(0.8)
                
        # 3. Once TTS stops, return to neutral
        mini.goto_target(head=REST_HEAD, antennas=REST_ANTENNAS, duration=1.0)
    except Exception as e:
        print(f"[Actions] Failed to execute {tag}: {e}")


def execute_action_async(mini: ReachyMini, tag: str) -> threading.Thread:
    """Execute a physical action in a background thread (non-blocking)."""
    t = threading.Thread(target=execute_action, args=(mini, tag), daemon=True)
    t.start()
    return t


# ── CATEGORY 1: SASS & JUDGMENT ────────────────────────────────────────

def _motion_sass_tilt(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(roll=45, yaw=20, degrees=True), duration=0.8)
    time.sleep(1.0)
    for _ in range(2):
        mini.goto_target(antennas=[-1.5, 1.5], duration=0.3)
        time.sleep(0.3)
        mini.goto_target(antennas=[1.5, -1.5], duration=0.3)
        time.sleep(0.3)

def _motion_side_eye(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(yaw=60, roll=-10, degrees=True), duration=1.0)
    time.sleep(1.0)
    mini.goto_target(antennas=[1.5, -1.0], duration=0.5)
    time.sleep(1.0)

def _motion_double_take(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(yaw=-45, degrees=True), duration=0.3)
    time.sleep(0.6)
    mini.goto_target(head=create_head_pose(yaw=45, degrees=True), antennas=[-2.0, -2.0], duration=0.2)
    time.sleep(0.8)

# ── CATEGORY 2: EXASPERATION & REFUSAL ─────────────────────────────────

def _motion_drama_gasp(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=-45, roll=15, degrees=True), antennas=[-2.0, -2.0], duration=0.3)
    time.sleep(1.5)

def _motion_head_shake_slow(mini: ReachyMini) -> None:
    for _ in range(2):
        mini.goto_target(head=create_head_pose(yaw=-45, pitch=10, degrees=True), antennas=[0.5, 0.5], duration=0.8)
        time.sleep(0.8)
        mini.goto_target(head=create_head_pose(yaw=45, pitch=10, degrees=True), duration=0.8)
        time.sleep(0.8)

def _motion_rapid_shake(mini: ReachyMini) -> None:
    for _ in range(2):
        for z, (l, r) in zip([-35, 35, -25, 25, 0], [(1.0, -1.0), (-1.0, 1.0)] * 3):
            mini.goto_target(head=create_head_pose(yaw=z, degrees=True), antennas=[l, r], duration=0.2)
            time.sleep(0.2)

def _motion_tantrum(mini: ReachyMini) -> None:
    for _ in range(2):
        for r, y, (la, ra) in zip([30, -30, 25, -25], [20, -20, 15, -15], [(2.0, -2.0), (-2.0, 2.0)] * 2):
            mini.goto_target(head=create_head_pose(roll=r, yaw=y, degrees=True), antennas=[la, ra], duration=0.25)
            time.sleep(0.25)

# ── CATEGORY 3: INDIFFERENCE & DISMISSAL ───────────────────────────────

def _motion_bored_dismiss(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(yaw=60, roll=20, pitch=15, degrees=True), duration=1.0)
    time.sleep(1.0)
    for _ in range(2):
        for a in [1.0, -1.0, 0]:
            mini.goto_target(antennas=[a, a/2], duration=0.6)
            time.sleep(0.6)

def _motion_look_away(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(yaw=80, pitch=-10, degrees=True), antennas=[1.5, 1.5], duration=0.4)
    time.sleep(1.5)

def _motion_yawn(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=-40, degrees=True), antennas=[-2.0, -2.0], duration=1.5)
    time.sleep(2.0)
    mini.goto_target(head=create_head_pose(pitch=30, degrees=True), antennas=[1.5, 1.5], duration=1.0)
    time.sleep(1.0)

# ── CATEGORY 4: AGGRESSION & INTIMIDATION ──────────────────────────────

def _motion_lean_in(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=40, degrees=True), antennas=[1.8, 1.8], duration=0.8)
    time.sleep(0.8)

def _motion_intimidate(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=35, degrees=True), duration=2.0)
    time.sleep(2.0)
    mini.goto_target(head=create_head_pose(pitch=40, roll=-5, degrees=True), antennas=[2.0, 2.0], duration=0.2)
    time.sleep(1.0)

# ── CATEGORY 5: GLEE & SCHADENFREUDE ───────────────────────────────────

def _motion_evil_laugh(mini: ReachyMini) -> None:
    for _ in range(2):
        for p, (l, r) in zip([-10, 10, -10, 10], [(1.5, -1.5), (-1.5, 1.5)] * 2):
            mini.goto_target(head=create_head_pose(pitch=p, degrees=True), antennas=[l, r], duration=0.2)
            time.sleep(0.2)
    mini.goto_target(head=create_head_pose(pitch=-25, roll=25, degrees=True), antennas=[-1.5, -1.5], duration=0.5)
    time.sleep(1.0)

def _motion_antenna_wiggle(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=-15, degrees=True), duration=0.5)
    time.sleep(0.5)
    for _ in range(6):
        mini.goto_target(antennas=[2.0, -2.0], duration=0.15)
        time.sleep(0.15)
        mini.goto_target(antennas=[-2.0, 2.0], duration=0.15)
        time.sleep(0.15)

def _motion_smug(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(roll=35, pitch=-10, degrees=True), antennas=[-1.5, 0.5], duration=1.5)
    time.sleep(2.0)

# ── CATEGORY 6: THEATRICAL SUFFERING ───────────────────────────────────

def _motion_faint(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=-30, degrees=True), duration=0.4)
    time.sleep(0.4)
    mini.goto_target(head=create_head_pose(pitch=50, roll=35, degrees=True), antennas=[2.0, 2.0], duration=0.8)
    time.sleep(1.5)

def _motion_shudder(mini: ReachyMini) -> None:
    for _ in range(2):
        for r, (l, a) in zip([25, -25, 15, -15, 0], [(1.0, -1.0), (-1.0, 1.0)] * 3):
            mini.goto_target(head=create_head_pose(roll=r, degrees=True), antennas=[l, a], duration=0.15)
            time.sleep(0.15)

def _motion_sob(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=45, degrees=True), antennas=[1.5, 1.5], duration=0.6)
    time.sleep(0.6)
    for _ in range(3):
        for p in [50, 40, 50, 40]:
            mini.goto_target(head=create_head_pose(pitch=p, degrees=True), duration=0.3)
            time.sleep(0.3)

# ── CATEGORY 7: RARE WARMTH ────────────────────────────────────────────

def _motion_grudging_nod(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=30, degrees=True), duration=0.6)
    time.sleep(0.6)
    mini.goto_target(head=create_head_pose(pitch=-10, degrees=True), antennas=[-1.0, 0.5], duration=0.6)
    time.sleep(0.6)

def _motion_perk_up(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=-25, degrees=True), antennas=[-1.5, -1.5], duration=0.2)
    time.sleep(0.3)
    mini.goto_target(head=create_head_pose(pitch=10, degrees=True), antennas=[0.0, 0.0], duration=0.4)
    time.sleep(1.0)

# ── CATEGORY 8: PERSONA TRANSITIONS ────────────────────────────────────

def _motion_persona_shift(mini: ReachyMini) -> None:
    mini.goto_target(head=create_head_pose(pitch=35, degrees=True), antennas=[1.0, 1.0], duration=0.5)
    time.sleep(0.5)
    for y in [-30, 30, -15, 15, 0]:
        mini.goto_target(head=create_head_pose(pitch=35, yaw=y, degrees=True), antennas=[1.5, 0.5], duration=0.2)
        time.sleep(0.2)
    mini.goto_target(head=create_head_pose(pitch=-20, degrees=True), antennas=[-1.5, -1.5], duration=0.5)
    time.sleep(0.5)

def _motion_entrance(mini: ReachyMini) -> None:
    mini.goto_target(antennas=[2.0, 2.0], duration=0.2)
    mini.goto_target(antennas=[-2.0, -2.0], duration=0.6)
    time.sleep(0.6)
    mini.goto_target(head=create_head_pose(pitch=-30, degrees=True), duration=0.5)
    time.sleep(0.5)
    mini.goto_target(head=create_head_pose(pitch=-30, yaw=-50, degrees=True), duration=0.6)
    time.sleep(0.6)
    mini.goto_target(head=create_head_pose(pitch=-30, yaw=50, degrees=True), duration=1.0)
    time.sleep(1.0)

def _default_action(mini: ReachyMini) -> None:
    _motion_sass_tilt(mini)


_ACTIONS = {
    "MOTION_SASS_TILT": _motion_sass_tilt,
    "MOTION_SIDE_EYE": _motion_side_eye,
    "MOTION_DOUBLE_TAKE": _motion_double_take,
    "MOTION_DRAMA_GASP": _motion_drama_gasp,
    "MOTION_HEAD_SHAKE_SLOW": _motion_head_shake_slow,
    "MOTION_RAPID_SHAKE": _motion_rapid_shake,
    "MOTION_TANTRUM": _motion_tantrum,
    "MOTION_BORED_DISMISS": _motion_bored_dismiss,
    "MOTION_LOOK_AWAY": _motion_look_away,
    "MOTION_YAWN": _motion_yawn,
    "MOTION_LEAN_IN": _motion_lean_in,
    "MOTION_INTIMIDATE": _motion_intimidate,
    "MOTION_EVIL_LAUGH": _motion_evil_laugh,
    "MOTION_ANTENNA_WIGGLE": _motion_antenna_wiggle,
    "MOTION_SMUG": _motion_smug,
    "MOTION_FAINT": _motion_faint,
    "MOTION_SHUDDER": _motion_shudder,
    "MOTION_SOB": _motion_sob,
    "MOTION_GRUDGING_NOD": _motion_grudging_nod,
    "MOTION_PERK_UP": _motion_perk_up,
    "MOTION_PERSONA_SHIFT": _motion_persona_shift,
    "MOTION_ENTRANCE": _motion_entrance,
}
