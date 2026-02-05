from langgraph.graph import StateGraph, MessagesState, START, END, add_messages
from langchain_openai import ChatOpenAI
from typing_extensions import TypedDict
from typing import Annotated
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

import os
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_KEY")
)

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    # The `add_messages` function is a special reducer.
    # Instead of overwriting the 'messages' list, it appends new messages to it.

def add_human_message(state: AgentState)-> AgentState:
    new_message = HumanMessage(content=input("Enter you query:"))
    return {'messages':[new_message]}

def add_ai_message(state: AgentState)-> AgentState:
    current_messages = state["messages"]
    last_message = current_messages[-1].content

    response = llm.invoke([
        {
        "role":"system",
        "content":f"""You are a helpful assistant named Test bot that help user.
            """
    },
    {
        "role": "user",
        "content": last_message
    },
    
    ])
    new_message = AIMessage(content=response.content)
    return {'messages':[new_message]}

graph = StateGraph(AgentState)

graph.add_node("human", add_human_message)
graph.add_node("AI", add_ai_message)

graph.add_edge(START, "human")
graph.add_edge("human", "AI")
graph.add_edge("AI", END)

graph = graph.compile()

final_state = graph.invoke({"messages": []})
print(final_state)