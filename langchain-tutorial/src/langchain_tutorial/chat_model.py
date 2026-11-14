from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, HumanMessage, SystemMessage
from rich import print as rprint

load_dotenv("../secrets.env")

base_model = init_chat_model(model="gpt-6-luna", reasoning="none")
advanced_model = init_chat_model(model="gpt-6.1-terra", reasoning="medium")
conversation = [
    SystemMessage(
        "You are a helpful, kind assistant helping users answers requestion regarding programming"
    ),
    HumanMessage("What is Python?"),
    AIMessage(
        "Python is a popular, beginner-friendly programming language known for clear, readable code. It’s used for web development, automation, data analysis, artificial intelligence, and more. Python is interpreted, works across major operating systems, and has a large collection of libraries that help developers build things quickly."
    ),
    HumanMessage(
        "When was it released? and who was the developer. Give me a brief history of it's origin."
    ),
]

# response = model.invoke(conversation)
# rprint(response)
full_response = None
# rprint(response.content)
for chunk in base_model.stream(conversation):
    rprint(chunk.text, end="", flush=True)
    full_response = chunk if full_response is None else full_response + chunk

conversation.append(full_response)
rprint(conversation)
