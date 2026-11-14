from dotenv import find_dotenv, load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import AnyMessage, HumanMessage, SystemMessage
from rich import print as rprint

load_dotenv(find_dotenv())
model = init_chat_model(
    model="gpt-6-luna",
)
conversation: list[AnyMessage] = [
    SystemMessage(
        "You are a helpful, kind assistant helping users provide answers regarding programming"
    ),
]


def main():
    while True:
        user_input = input("you (Write quit to break:)>")
        rprint(f"User: {user_input}")
        if user_input.strip() in ("quit", ""):
            break

        conversation.append(HumanMessage(user_input))

        full_response = None

        rprint("ai>")
        for chunk in model.stream(conversation):
            rprint(chunk.text, end="", flush=True)
            full_response = chunk if full_response is None else full_response + chunk
        print()

        if full_response is not None:
            conversation.append(full_response)


if __name__ == "__main__":
    main()
