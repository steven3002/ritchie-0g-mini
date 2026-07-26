import time
from ritchie.state import init_state, get_state, update_after_interaction, increment_grudge
from ritchie.character import build_system_prompt

def main():
    print("🎭 RITCHIE MOCK INTERACTION (State & Personality Check)")
    print("=" * 60)
    print("Note: This won't call 0G Compute (due to balance error).")
    print("Instead, it will show you exactly how Ritchie is tracking you ")
    print("and what his 'System Prompt' looks like behind the scenes.")
    print("=" * 60)

    # Initialize state
    state = init_state()
    
    print(f"\n[System] Ritchie's Persona chosen for this session: {state['current_persona']}")
    print("Type something. Try 'My name is [Your Name]' or 'ignore'. Type 'quit' to exit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except EOFError:
            break

        if not user_input:
            continue
        if user_input.lower() in ["quit", "exit"]:
            break

        # Simulate ignoring Ritchie
        if user_input.lower() == "ignore":
            grudge = increment_grudge()
            print(f"\n>> You ignored Ritchie. Grudge count is now {grudge}.")
            update_after_interaction("") # still updates time
        else:
            # Update state based on what user said
            update_after_interaction(user_input)

        # Get the latest state
        current_state = get_state()
        
        # Build the system prompt that would be sent to the LLM
        prompt = build_system_prompt(current_state)

        print("\n" + "-" * 40)
        print("🧠 WHAT RITCHIE IS THINKING (System Prompt Update):")
        print("-" * 40)
        print(prompt)
        print("-" * 40 + "\n")

if __name__ == "__main__":
    main()
