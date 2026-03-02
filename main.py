from agent import app

def main():
    print("🚀 SentinAI: System Agentowy uruchomiony.")

    task = "Sprawdź cenę NVIDIA (NVDA) i zapisz raport w nvidia_news.txt"
    inputs = {"messages": [{"role": "user", "content": task}]}

    print(f"📋 Zadanie: {task}\n" + "-" * 30)

    for output in app.stream(inputs):
        for key, value in output.items():
            print(f"\n[Węzeł: {key}]")
            last_msg = value["messages"][-1]

            # Jeśli to wiadomość od modelu (AI) z tool_calls
            if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
                for tc in last_msg.tool_calls:
                    print(f"🛠️ Planowana akcja: {tc['name']}({tc['args']})")

            # Jeśli to wiadomość od narzędzia (Action)
            elif hasattr(last_msg, "content") and key == "action":
                print(f"⚙️ Wynik narzędzia: {last_msg.content}")

            # Jeśli to końcowa odpowiedź tekstowa
            else:
                print(f"💬 AI mówi: {last_msg.content}")

    print("\n✅ Proces zakończony.")

if __name__ == "__main__":
    main()