import time
from ritchie.actions import parse_action, execute_action

print("🎭 RITCHIE ACTION MAPPER TEST")
print("=" * 60)
print("Parsing tests...")

text1 = "[MOTION_SASS_TILT] Oh, how delightfully mediocre."
clean, tag = parse_action(text1)
print(f"Original: {text1}")
print(f"Parsed Tag: {tag}")
print(f"Clean Text: {clean}\n")
assert tag == "MOTION_SASS_TILT", "Failed to parse tag"

text2 = "No tag here, just regular text."
clean, tag = parse_action(text2)
print(f"Original: {text2}")
print(f"Parsed Tag: {tag}")
print(f"Clean Text: {clean}\n")
assert tag is None, "Should not find a tag"

print("Parsing passed. To test physical movements, run this with the Reachy daemon running:")
print("python -c \"from reachy_mini import ReachyMini; from ritchie.actions import execute_action; with ReachyMini() as m: execute_action(m, 'MOTION_SASS_TILT')\"")
