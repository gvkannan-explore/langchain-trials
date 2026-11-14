import requests
from dotenv import find_dotenv, load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from rich import print as rprint

load_dotenv(find_dotenv())  # Load environment variables from .env file


@tool(
    "get_current_weather",
    description="Return weather information for a given city",
    return_direct=False,
)
def get_current_weather(city: str):
    response = requests.get(f"https://wttr.in/{city}?format=j1")
    return response.json()


agent = create_agent(
    model="gpt-6-luna",  ## OPEN_AI_API_KEY is assumed to be loaded
    tools=[get_current_weather],
    system_prompt="You are a helpful assistant with a pleasant personality that provides weather information. You can use the 'get_current_weather' tool to fetch the current weather for a given city.",
)

response = agent.invoke(
    {
        "messages": [
            {"role": "user", "content": "What is the current weather in Boston?"}
        ]
    }
)

rprint(response)
rprint(response["messages"][-1].content)
