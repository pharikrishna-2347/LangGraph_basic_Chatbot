from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage
from typing import TypedDict, Annotated
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from langchain_groq import ChatGroq


load_dotenv()


llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2)
#reply = llm.invoke("Explain recursion in one sentence.")
#print(reply.content)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state:ChatState)->ChatState:
    messages = state['messages']
    reply = llm.invoke(messages)
    #messages.append(reply)
    return {"messages": reply}

checkpointer = InMemorySaver()
#initial_state = {'messages':['What is the capital of India?']} 
graph = StateGraph(ChatState)

graph.add_node('chat_node',chat_node)

graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

chatbot = graph.compile(checkpointer=checkpointer)

