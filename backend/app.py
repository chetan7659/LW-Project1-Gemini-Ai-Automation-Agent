from backend.planner import plan_and_execute

def run_agent():
    print("🤖 ChatGPT Automation Agent (Gemini). Type 'exit' to quit.\n")
    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Goodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ["exit", "quit"]:
            print("👋 Goodbye!")
            break

        try:
            response = plan_and_execute(user_input)
        except Exception as e:
            response = f"⚠️ Error during execution: {e}"
        print(f"Agent: {response}\n")
