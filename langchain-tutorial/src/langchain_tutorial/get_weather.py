from dataclasses import dataclass

import requests
from dotenv import find_dotenv, load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import ToolRuntime, tool
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import InMemorySaver
from rich import print as rprint

load_dotenv(find_dotenv())  # Load environment variables from .env file
SYSTEM_PROMPT_WEATHER = "You are a helpful assistant with a pleasant personality that provides weather information. You can use the 'get_current_weather' tool to fetch the current weather for a given city."


@dataclass
class Context:
    user_id: str


@dataclass
class ResponseFormat:
    summary: str
    temperature_celsius: float
    temperature_fahrenheit: float
    humidity: float


@tool(
    "get_current_weather",
    description="Return weather information for a given city",
    return_direct=False,
)
def get_current_weather(city: str):
    response = requests.get(f"https://wttr.in/{city}?format=j1")
    return response.json()


@tool("locate_user", description="Look up user location based on context")
def locate_user(runtime: ToolRuntime[Context]):
    match runtime.context.user_id:
        case "ABC123":
            return "Vienna"
        case "XYZ456":
            return "London"
        case "HJK111":
            return "Paris"
        case _:
            return "Unknown"


weather_model = init_chat_model(
    "gpt-6-luna",
)
checkpointer = InMemorySaver()

weather_agent = create_agent(
    model=weather_model,  ## OPEN_AI_API_KEY is assumed to be loaded
    tools=[get_current_weather, locate_user],
    system_prompt=SYSTEM_PROMPT_WEATHER,
    context_schema=Context,
    response_format=ResponseFormat,
    checkpointer=checkpointer,
)

config: RunnableConfig = {"configurable": {"thread_id": 2}}

response = weather_agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "What is the current weather in Boston? And is this usual?",
            }
        ]
    },
    config=config,
    context=Context(user_id="ABC123"),
)

rprint(response)
rprint(response["structured_response"])
