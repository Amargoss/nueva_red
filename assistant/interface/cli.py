from __future__ import annotations


class AssistantCLI:
    def __init__(self, run_query) -> None:
        self.run_query = run_query

    def start(self) -> None:
        print("AVI08 Assistant CLI. Type 'exit' to quit.")
        while True:
            user_input = input("You> ").strip()
            if user_input.lower() in {"exit", "quit"}:
                print("Assistant> Goodbye!")
                return
            result = self.run_query(user_input)
            print(f"Assistant> {result['outputs'][0]['output']}")
            print(f"Reflection> {result['reflection']}")
