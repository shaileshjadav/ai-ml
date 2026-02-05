from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.mongodb import MongoDBSaver  

from langchain_openai import ChatOpenAI
from typing_extensions import TypedDict
from typing import TypedDict, List, Union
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

class MemoryAgent(TypedDict):
    messages:List[Union[HumanMessage,AIMessage]]

def llm_call(state: MemoryAgent)-> MemoryAgent:
    response = llm.invoke(state['messages'])
    new_message = AIMessage(content=response.content)
    state['messages'].append(new_message)
    return state


with MongoDBSaver.from_conn_string(os.getenv("DB_URI")) as checkpointer: 

    graph = StateGraph(MemoryAgent)

    # graph.add_node("human", add_human_message)
    graph.add_node("AI", llm_call)

    # graph.add_edge(START, "human")
    # graph.add_edge("human", "AI")
    # graph.add_edge("AI", END)

    
    graph.add_edge(START, "AI")
    graph.add_edge("AI", END)

    graph_with_checkpointer = graph.compile(checkpointer=checkpointer)

    config = {"configurable":{"thread_id":"1"}}

    conversation_history = []

    user_input = input("Enter: ")
    while user_input != "exit":
        conversation_history.append(HumanMessage(content=user_input))
        # print("History: ", conversation_history)
        result = graph_with_checkpointer.invoke({"messages": conversation_history}, config)
        # print(result)
        conversation_history = result['messages']
        print("AI:",  conversation_history[-1].content)
        user_input = input("Enter: ")    