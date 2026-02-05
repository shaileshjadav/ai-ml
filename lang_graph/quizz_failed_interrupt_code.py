"""
Problem Statement: Build a LangGraph where the agent quizzes a user with basic math problems. The agent continues looping and asking questions until either:
The user gets 3 correct answers (exit with “success”),
Or the user gets 2 wrong answers (exit with “fail”).

"""


"""
start -> greeting -> ask_question ->check_anwer->
                            -> correct->loop back to ask_question
                            ->incorrect -> loop back to ask_question
                            -> exit condtions -> success/fail -> end


"""

from langgraph.graph import StateGraph, MessagesState, START, END, add_messages
from langchain_openai import ChatOpenAI
from typing_extensions import TypedDict
from typing import List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from pydantic import BaseModel, Field
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

import os
from dotenv import load_dotenv
import json

load_dotenv()

llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_KEY")
)


class QuestionDetails(BaseModel):
    """Identifying information question and answer."""
    question: str = Field(description="The name of the product reviewed")
    options: List[str] = Field(description="The product rating from 1 to 5")
    answer: str = Field(description="A short summary of the review")

structured_llm = llm.with_structured_output(QuestionDetails)


class AgentState(TypedDict):
      name: str
      correctAnswer: int
      wrongAnswer: int
      totalQuestions: int
      currentQuestion: str
      userAnswer: str
      score: int
      failure: int


def greeting_node(state: AgentState)-> AgentState:
  state["name"] = f"Hi there, {state['name']}"
  state['score'] = 0
  state['failure'] = 0

  return state

def generate_question_node(state: AgentState)-> AgentState:
  
  response = structured_llm.invoke([
       {
        "role": "system",
        "content": "You are a quiz master who asks coding-related multiple-choice questions. Each question should have 4 options for the user to choose from. You must also provide the correct answer in the following JSON format:\n\nJSON format: {\"question\": string, \"options\": [string, string, string, string], \"answer\": string}"
        },
    ])
  
  print(type(response))
  print(response)
  
#   print(f"response from LLM: {response.content}")
#   parsed_response = json.loads(response.content)

  state['currentQuestion'] = f"Question: {response.question} \n\n\n Options: {response.options}"
  state["correctAnswer"] = response.answer

  return state

def get_user_answer_node(state: AgentState)-> AgentState:
    # Pause execution; payload shows up under result["__interrupt__"]
    userAnswer = interrupt({
        "instruction": "Question:",
        "content": state["currentQuestion"]
    })
    state["userAnswer"] = userAnswer
#   state["userAnswer"] = input("Enter anwer:")
#   print("user answered: ", state['userAnswer'])

#   return state


def check_answer_node(state:  AgentState)-> AgentState:
  if state["userAnswer"] == state["correctAnswer"]:
    state['score']+=1
    print("Correct Answer")
  else:
    state['failure']+=1
    print("Wrong Answer")
  return state

def should_continue(state: AgentState)-> AgentState:
  if state["score"] == 3:
    return "exit_success"
  elif state["failure"] == 2:
      return "exit_fail"
  else:
      return "loop"

def end_node(state: AgentState) -> AgentState:
    print(f"\n{state['name']}, quiz finished!")
    print(f" Score: {state['score']} | Failures: {state['failure']}")
    return state


graph = StateGraph(AgentState)

graph.add_node("greeting", greeting_node)
graph.add_node("generate_question", generate_question_node)
graph.add_node("get_user_answer", get_user_answer_node)
graph.add_node("check_answer", check_answer_node)
graph.add_node("exit_success", end_node)
graph.add_node("exit_fail", end_node)


graph.add_edge(START, "greeting")
graph.add_edge("greeting", "generate_question")
graph.add_edge("generate_question", "get_user_answer")
graph.add_edge("get_user_answer", "check_answer")

graph.add_conditional_edges(
    "check_answer",
    should_continue,
    {
       "loop": "generate_question",
       "exit_success": "exit_success",
       "exit_fail": "exit_fail"
    }
)

graph.add_edge("exit_success",END)
graph.add_edge("exit_fail",END)

checkpointer = InMemorySaver()

graph = graph.compile(checkpointer=checkpointer)

initial_state: AgentState = {
    "name": "Shailesh",
    "score": 0,
    "failures": 0,
    "current_question": "",
    "correct_answer": 0,
    "answer": None,
}

config = {"configurable": {"thread_id": "q-1"}}
          
user_state = graph.invoke(initial_state, config)
print(user_state["__interrupt__"]) 

final_state = graph.invoke(
    user_state,
    config=config,
)

print(final_state)