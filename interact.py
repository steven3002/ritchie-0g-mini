import time
from ritchie.state import init_state, get_state, update_after_interaction, increment_grudge
from ritchie.character import build_messages
from ritchie.brain import ask
from ritchie.actions import parse_action

def main():
    print("🎭 RITCHIE LIVE CLI TEST (Connecting to 0G Compute...)")
    print("=" * 60)
    
    # Initialize state
    state = init_state()
    history = []
    
    print(f"[System] Ritchie's Persona chosen for this session: {state['current_persona']}")
    print("Type your message. Type 'ignore' to test grudges. Type 'quit' to exit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except EOFError:
            break

        if not user_input:
            continue
        if user_input.lower() in ["quit", "exit"]:
            break

        if user_input.lower() == "ignore":
            grudge = increment_grudge()
            update_after_interaction("")
            print(f">> You ignored Ritchie. Grudge count is now {grudge}.")
            continue

        # Update state based on user input (infers time of day, catches names, etc.)
        update_after_interaction(user_input)

        # Build messages for the LLM
        messages = build_messages(user_input, get_state(), history)
        
        print("\n[Ritchie is thinking...]")
        try:
            # Send to 0G Compute
            raw_response = ask(messages)
            
            # Parse the action tag from the LLM's text
            clean_text, tag = parse_action(raw_response)
            
            # Print the output
            print("-" * 60)
            if tag:
                print(f"🤖 [PHYSICAL ACTION FIRED]: {tag}")
            else:
                print(f"🤖 [PHYSICAL ACTION FIRED]: No tag found (Default subtle tilt)")
                
            print(f"🗣️  Ritchie: {clean_text}")
            print("-" * 60 + "\n")
            
            # Update history for the next turn
            history.append({"role": "user", "content": user_input})
            history.append({"role": "assistant", "content": raw_response})
            
        except Exception as e:
            print(f"\n❌ API Error: {e}\n")

if __name__ == "__main__":
    main()
