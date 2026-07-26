from ritchie.memory import load_memory, save_memory, record_session, add_fact

print("🧠 RITCHIE MEMORY TEST")
print("=" * 60)

mem = load_memory()
print(f"Initial Memory loaded. Grudge: {mem['grudge_count']}")

mem = add_fact(mem, "User doesn't know how to code.")
mem = add_fact(mem, "User drinks bad coffee.")
print(f"Facts stored: {mem['facts']}")

mem = record_session(
    memory=mem,
    summary="User asked a dumb question and I rolled my eyes.",
    grudge_delta=1,
    persona="Weary Victorian Butler",
    user_name="John"
)

save_memory(mem)
print("\nMemory saved to disk. Run this again and the grudge count will increase!")
