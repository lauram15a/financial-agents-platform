#!/usr/bin/env python3
#!/usr/bin/env python3

from dotenv import load_dotenv
load_dotenv()

import os
import sys
import json

from src.orchestrator.orchestrate import route_agent, run_agent

def main():
    print("GPT-5.2 Azure Orchestrator")
    print("Type 'exit' to quit\n")

    while True:
        user_input = input("user> ").strip()

        if user_input.lower() in ["exit", "quit"]:
            break

        agent = route_agent(user_input)
        result = run_agent(agent, user_input)

        print(f"\n[{agent}]\n{result}\n")


if __name__ == "__main__":
    main()