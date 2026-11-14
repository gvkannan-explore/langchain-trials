from dataclasses import dataclass

from dotenv import find_dotenv, load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, ModelResponse, wrap_model_call
from langchain.chat_models import init_chat_model
from rich import print as rprint

load_dotenv(find_dotenv())

base_model = init_chat_model(model="gpt-6-luna", reasoning={"effort": "none"})
advanced_model = init_chat_model(model="gpt-6.1-terra", reasoning={"effort": "medium"})


@dataclass
class Context:
    user_role: str


@wrap_model_call
def dynamic_model_selection(request: ModelRequest[Context], handler) -> ModelResponse:
    """
    Pick the model based on the user's role in the context
    """
    user_role = request.runtime.context.user_role

    if user_role == "expert":
        model = advanced_model
    else:
        model = base_model

    return handler(request.override(model=model))


agent = create_agent(
    model=base_model,
    middleware=[dynamic_model_selection],
    context_schema=Context,
)
response = agent.invoke(
    {
        "messages": [
            {"role": "user", "content": "Define a python function and it's limitations"}
        ],
    },
    context=Context(user_role="expert"),
)

rprint(response["messages"][-1].content)
