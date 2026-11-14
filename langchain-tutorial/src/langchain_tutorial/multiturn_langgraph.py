from dotenv import find_dotenv, load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from rich import print as rprint

load_dotenv(find_dotenv())

model = init_chat_model(model="gpt-6-luna", reasoning={"effort": "none"})

SYSTEM_PROMPT = SystemMessage("You are a helpful programming assistant")


## 1. Node: Start in, partial state out
def chat_node(state: MessagesState):
    response = model.invoke(
        [SYSTEM_PROMPT] + state["messages"]
    )  ## system prompt added here, not stored
    return {"messages": [response]}


## 2. Build the graph:
builder = StateGraph(MessagesState)
builder.add_node("chat", chat_node)
builder.add_edge(START, "chat")
builder.add_edge("chat", END)
graph = builder.compile(checkpointer=InMemorySaver())

## 3. Loop: send only the new message
config = {"configurable": {"thread_id": "1"}}


def main():
    while True:
        user_input = input("user> ")
        if user_input.strip() in ["quit", "q", ""]:
            break
        rprint("ai> ")

        for chunk, metadata in graph.stream(
            {"messages": [HumanMessage(user_input)]},
            config=config,  # type: ignore
            stream_mode="messages",
        ):
            rprint(chunk.text, end="", flush=True)  # type: ignore
        rprint()


if __name__ == "__main__":
    main()
