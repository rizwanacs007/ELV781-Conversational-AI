# CLI for MoodMotivBot
import uuid
from graph.companion_flow import create_companion_workflow
from memory.session_store import store
from state.companion_state import CompanionState

def print_separator():
    print("\n" + "-"*60 + "\n")

def print_bot_response(response: str):
    print(f"🤖 Bot: {response}")

def main():
    """Main CLI loop"""
    print("🌟 Welcome to MoodMotivBot! 🌟")
    print("Your friend for motivation and emotional support")
    print("\nWhat I can help with:")
    print("  💪 Motivation & goal-setting")
    print("  💙 Emotional support & listening")
    print("  🫁 Breathing exercises & wellness")
    print("  🎉 Celebrating your wins")
    print("\nType 'exit' or 'quit' to end the conversation")
    print_separator()
    
    # Initialize workflow
    print("Loading AI systems...")
    workflow = create_companion_workflow()
    print("Ready!\n")
    
    # Session management
    session_input = input("Enter session ID (press Enter for new session): ").strip()
    session_id = session_input or f"cli-{uuid.uuid4().hex[:8]}"
    print(f"Session ID: {session_id}\n")
    
    # Check if returning user
    if store.session_exists(session_id):
        print("👋 Welcome back! I remember our previous conversations.\n")
    else:
        # Welcome message for new users
        print_bot_response("Hi! I'm MoodMotiv, your friend. How are you feeling today? 💙")
        print("\nI'm here to support you with motivation, emotional wellness, and just listening.")
        print("Feel free to share what's on your mind!\n")
    
    # Main conversation loop
    turn_count = 0
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Check for exit
            if user_input.lower() in ["exit", "quit", "bye", "goodbye"]:
                print_bot_response("Take care! Remember, I'm here whenever you need me. 💙")
                break
            
            turn_count += 1
            
            # Store user message in history
            store.append_message(session_id, "user", user_input)
            
            # Build state
            state: CompanionState = {
                "session_id": session_id,
                "user_message": user_input,
                "slots": {},
                "goals": store.get_goals(session_id)
            }
            
            # Run workflow
            print("\n[Processing...]")
            try:
                result = workflow.invoke(state)
            except Exception as e:
                print(f"\n❌ Error processing message: {e}")
                continue
            
            # Extract and display response
            response = result.get("response", "I'm not sure how to respond to that.")
            print_bot_response(response)
            
            # Store bot response
            store.append_message(session_id, "assistant", response)
            
            # Show suggested actions if available
            suggested_actions = result.get("suggested_actions", [])
            if suggested_actions and len(suggested_actions) > 0:
                print("\n Suggested actions:")
                for i, action in enumerate(suggested_actions[:3], 1):
                    print(f"   {i}. {action}")
            
            # Show quick replies if available
            quick_replies = result.get("quick_replies", [])
            if quick_replies and len(quick_replies) > 0:
                print("\n Quick replies:")
                for reply in quick_replies:
                    print(f"   • {reply}")
            
            print_separator()
            
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            break
        except EOFError:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            continue
    
    # Session summary
    print("\n" )
    print("📊 Session Summary")
    print(f"Conversation turns: {turn_count}")
    
    mood_history = store.get_mood_history(session_id)
    if mood_history:
        print(f"Mood states tracked: {len(mood_history)}")
        latest_mood = mood_history[-1]
        print(f"Latest mood: {latest_mood.get('mood')} (intensity: {latest_mood.get('intensity')}/10)")
    
    wins = store.get_wins(session_id)
    if wins:
        print(f"\n🏆 Wins celebrated: {len(wins)}")
        for win in wins[-3:]:
            print(f"   ✅ {win['achievement']}")
    
    goals = store.get_goals(session_id)
    if goals:
        print(f"\n🎯 Goals set: {len(goals)}")
        for area, goal_data in goals.items():
            print(f"   • {area}: {goal_data['goal']}")
    


if __name__ == "__main__":
    main()
