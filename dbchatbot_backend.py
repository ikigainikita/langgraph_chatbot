from langgraph.graph  import StateGraph, START, END
from typing import TypedDict , Annotated 
from langchain_core.messages import BaseMessage , HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama.llms import OllamaLLM
from langgraph.graph.message import add_messages
from langchain_core.runnables import RunnableConfig
from dotenv import load_dotenv
load_dotenv()
import sqlite3
class ChatState(TypedDict):
    messages:Annotated[list[BaseMessage],add_messages]

model = OllamaLLM(model="deepseek-v3.1:671b-cloud")
def chat_node(state:ChatState,config: RunnableConfig):
    messages=state['messages']
    response=model.invoke(messages,config=config)
    return {'messages':response}
conn=sqlite3.connect(database='chatbot.db',check_same_thread=False)
checkpointer=SqliteSaver(conn=conn)
graph =StateGraph(ChatState)
graph.add_node('chat_node',chat_node)
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)
chatbot=graph.compile(checkpointer=checkpointer)
def retrieve_all_threads():
    all_threads=set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return list(all_threads)


##config = {'configurable': {'thread_id': 'thread_fresh'}}


##response=chatbot.invoke(
    {'messages': [HumanMessage(content="hello")]},
    config=config
#)
#print(response)///
    