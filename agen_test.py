from agent import chat_with_ai

# ==========================================
# CLI CHAT AGENT
# ==========================================

def chat_cli():
    """CLI interaktif untuk chat dengan AI."""
    print("=" * 50)
    print("  AI CHAT AGENT (CLI)")
    print("=" * 50)
    print("Ketik 'exit' untuk keluar")
    print("=" * 50)

    while True:
        print()
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "keluar"]:
            print("Goodbye!")
            break

        try:
            print("\nAI: ", end="", flush=True)
            jawaban = chat_with_ai(user_input)
            print(jawaban)
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    chat_cli()
