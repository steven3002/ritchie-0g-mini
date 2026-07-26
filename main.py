"""
main.py — Ritchie's Core Operating System.

Wires together the Reachy Mini hardware, 0G Compute LLM,
TTS engine, state monitor, and memory persistence.
"""

import time
import pyttsx3
import traceback
import threading
import queue

from ritchie.state import init_state, get_state, update_after_interaction
from ritchie.character import build_messages
from ritchie.brain import ask
from ritchie.actions import parse_action, execute_action_async, _ACTIONS, SPEAKING_EVENT, idle_animation_loop
from ritchie.memory import load_memory, save_memory, record_session
from ritchie.stt import listen_and_transcribe

try:
    from reachy_mini import ReachyMini
    HARDWARE_ENABLED = True
except ImportError:
    HARDWARE_ENABLED = False
    print("[Warning] reachy-mini SDK not installed. Running in mock hardware mode.")
    class ReachyMini:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def goto_target(self, **kwargs): pass


class RitchieOS:
    def __init__(self):
        self.memory = load_memory()
        self.state = init_state(self.memory)
        self.history = []
        
    def speak(self, text: str):
        """Play TTS synchronously."""
        try:
            # Re-initialize engine per utterance to avoid Windows COM loop bugs
            engine = pyttsx3.init()
            engine.setProperty('rate', 180)
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"[TTS Error] {e}")

    def run(self):
        print(f"\n🎭 BOOTING RITCHIE OS...")
        print(f"Persona: {self.state['current_persona']}")
        print(f"Grudge Level: {self.state['grudge_count']}")
        print("Hardware:", "ENABLED" if HARDWARE_ENABLED else "MOCKED")
        print("=" * 60)
        
        with ReachyMini() as mini:
            # Start continuous idle animation loop
            threading.Thread(target=idle_animation_loop, args=(mini,), daemon=True).start()

            # The Grand Entrance
            execute_action_async(mini, "MOTION_ENTRANCE")
            self.speak("I am awake. And already disappointed.")
            
            # Asynchronous input queue
            input_queue = queue.Queue()
            LISTENING_EVENT = threading.Event()
            
            def get_user_input():
                while True:
                    try:
                        cmd = input("\nYou (type 'v' to speak): ").strip()
                        if cmd.lower() == "v":
                            LISTENING_EVENT.set()
                            voice_text = listen_and_transcribe()
                            LISTENING_EVENT.clear()
                            if voice_text:
                                print(f"🗣️  [You said]: {voice_text}")
                                input_queue.put(voice_text)
                            else:
                                print("\nYou (type 'v' to speak): ", end="", flush=True)
                        else:
                            input_queue.put(cmd)
                    except (EOFError, KeyboardInterrupt):
                        break
                    
            threading.Thread(target=get_user_input, daemon=True).start()
            
            last_interaction_time = time.time()
            
            while True:
                try:
                    try:
                        # Wait 1 second at a time so we don't block indefinitely
                        user_input = input_queue.get(timeout=1.0)
                        last_interaction_time = time.time()
                    except queue.Empty:
                        # If no input, check if 20 seconds have passed AND we aren't already listening or speaking
                        if time.time() - last_interaction_time > 20 and not LISTENING_EVENT.is_set() and not SPEAKING_EVENT.is_set():
                            print("\n[Ritchie is getting bored...]")
                            prompt = "[SYSTEM] The user has been completely silent and ignoring you for 20 seconds. Make a spontaneous, highly sarcastic but witty comment about being ignored or bored, demanding their attention."
                            
                            messages = build_messages(prompt, get_state(), self.history)
                            raw_response = ask(messages)
                            clean_text, tag = parse_action(raw_response)
                            
                            print("-" * 60)
                            if tag:
                                print(f"🤖 [SPONTANEOUS ACTION]: {tag}")
                                execute_action_async(mini, tag)
                            else:
                                execute_action_async(mini, "MOTION_SASS_TILT")
                                
                            print(f"🗣️  Ritchie: {clean_text}")
                            print("-" * 60)
                            
                            SPEAKING_EVENT.set()
                            self.speak(clean_text)
                            SPEAKING_EVENT.clear()
                            
                            self.history.append({"role": "assistant", "content": raw_response})
                            print("\nYou (type 'v' to speak): ", end="", flush=True)
                            
                            last_interaction_time = time.time()
                        continue

                    if user_input.lower() in ["quit", "exit", "shutdown"]:
                        break
                    if not user_input:
                        continue

                    # 1. Update State
                    update_after_interaction(user_input)
                    
                    # 2. Build LLM Prompt
                    messages = build_messages(user_input, get_state(), self.history)
                    
                    # 3. Call 0G Compute
                    print("[Thinking...]")
                    raw_response = ask(messages)
                    
                    # 4. Parse Action & Text
                    clean_text, tag = parse_action(raw_response)
                    
                    print("-" * 60)
                    if tag:
                        print(f"🤖 [ACTION]: {tag}")
                        execute_action_async(mini, tag)
                    else:
                        execute_action_async(mini, "MOTION_SASS_TILT")
                        
                    print(f"🗣️  Ritchie: {clean_text}")
                    print("-" * 60)
                    
                    # 5. Speak (blocks until finished)
                    SPEAKING_EVENT.set()
                    self.speak(clean_text)
                    SPEAKING_EVENT.clear()
                    
                    # 6. Save to short-term history
                    self.history.append({"role": "user", "content": user_input})
                    self.history.append({"role": "assistant", "content": raw_response})
                    last_interaction_time = time.time()

                except KeyboardInterrupt:
                    break
                except Exception as e:
                    print(f"❌ Error: {e}")
                    traceback.print_exc()

            self._shutdown(mini)

    def _shutdown(self, mini):
        print("\n[System] Shutting down...")
        # Fire closing animation
        execute_action_async(mini, "MOTION_LOOK_AWAY")
        self.speak("Goodbye. Try not to ruin anything while I'm asleep.")
        
        # Save to long term memory
        summary = f"Session lasted {self.state['messages_this_session']} turns."
        # In a full implementation, you'd call summarise_session_with_llm() here
        self.memory = record_session(
            memory=self.memory,
            summary=summary,
            grudge_delta=self.state['grudge_count'] - self.memory.get('grudge_count', 0),
            persona=self.state['current_persona'],
            user_name=self.state['user_name']
        )
        save_memory(self.memory)


if __name__ == "__main__":
    app = RitchieOS()
    app.run()
