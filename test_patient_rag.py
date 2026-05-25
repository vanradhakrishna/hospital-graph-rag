from agent.hospital_agent import (
    HospitalAgent
)


def run_hospital_agent():

    print("\n" + "=" * 60)
    print("AI Hospital Assistant Started")
    print("Talk naturally with the assistant.")
    print("Type 'exit' anytime to stop.")
    print("=" * 60 + "\n")

    # Create ONE agent instance
    # memory stays alive
    agent = HospitalAgent()

    while True:

        try:

            user_input = input(
                "You: "
            ).strip()

            # Exit anytime
            if user_input.lower() in [
                "exit",
                "quit",
                "bye"
            ]:

                print(
                    "\nAssistant: "
                    "Take care. Goodbye!"
                )

                break

            # Ignore empty input
            if not user_input:

                print(
                    "\nAssistant: "
                    "Please tell me "
                    "what symptoms or "
                    "concerns you have."
                )

                continue

            # Agent decides dynamically
            response = agent.chat(
                user_input
            )

            print(
                f"\nAssistant: "
                f"{response}"
            )

            print(
                "\n" + "-" * 60
            )

        except KeyboardInterrupt:

            print(
                "\n\nAssistant: "
                "Session ended."
            )

            break

        except Exception as e:

            print(
                f"\nAssistant Error: "
                f"{str(e)}"
            )


if __name__ == "__main__":

    run_hospital_agent()