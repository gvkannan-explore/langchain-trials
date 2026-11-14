from dataclasses import dataclass

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from rich import print as rprint

load_dotenv("../secrets.env")


@dataclass
class Context:
    user_role: str


@dynamic_prompt
def user_role_prompt(request: ModelRequest[Context]) -> str:
    """
    Change the agent/model behavior based on context
    """
    user_role = request.runtime.context.user_role

    base_prompt = "You are a helpful and concise assistant."

    match user_role:
        case "expert":
            return f"{base_prompt} Provide detailed technical response"
        case "beginner":
            return f"{base_prompt} Keep your explanation at a high level and beginner-friendly."
        case "child":
            return f"{base_prompt} Explain like you are talking to a 5-year old. Keep it very simple and easy to understand."
        case _:
            return base_prompt


agent = create_agent(
    model="gpt-6-luna",
    middleware=[user_role_prompt],
    context_schema=Context,
)
response = agent.invoke(
    {
        "messages": [{"role": "user", "content": "Explain PCA"}],
    },
    context=Context(user_role="child"),
)

rprint(response["messages"][-1].content)
