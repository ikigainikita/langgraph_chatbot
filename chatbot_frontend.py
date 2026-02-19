# this is the frontend of my chatbot
import streamlit as st 
from langchain_core.messages import HumanMessage
from dbchatbot_backend import chatbot,retrieve_all_threads
import uuid
#utitity functions
def generate_thread_id():
    thread_id=uuid.uuid4()
    return thread_id
def reset_chat():
    thread_id=generate_thread_id()
    st.session_state['thread_id']=thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history']=[]
def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)
def load_convo(thread_id):
    return chatbot.get_state(config= {'configurable': {'thread_id': thread_id}}).values.get('messages', [])

## session setup 
if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]
if 'thread_id' not in st.session_state:
    st.session_state['thread_id']=generate_thread_id()
if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads']=retrieve_all_threads()
add_thread(st.session_state['thread_id'])


#### sidebar ui
st.sidebar.title("LANGGRAPH CHATBOT")
if st.sidebar.button('New Chat'):
    reset_chat()
st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads']:
     if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id']=thread_id
        messages= load_convo(thread_id)
        temp_messages=[]
        for msg in messages:
            if isinstance (msg,HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role':role,'content':msg.content})
        st.session_state['message_history']=temp_messages

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])
    
user_input=st.chat_input('type here')
config = {'configurable': {'thread_id': st.session_state['thread_id']}}
if user_input:
    st.session_state['message_history'].append({'role':'user','content':user_input})
    with st.chat_message('user'):
        st.text(user_input)
    result = chatbot.invoke(
    {'messages': [HumanMessage(content=user_input)]},
    config=config
    )
    ai_message = result['messages'][-1].content

    with st.chat_message("assistant"):
        st.write(ai_message)
    st.session_state['message_history'].append({'role':'assistant','content':ai_message})

