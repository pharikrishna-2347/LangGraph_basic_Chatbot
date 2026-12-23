import streamlit as st
from chatbot_backend import chatbot
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
import uuid

def generate_thread_id():
    return uuid.uuid4()

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    # Check if messages key exists in state values, return empty list if not
    return state.values.get('messages', [])

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()
    #add_thread(st.session_state['thread_id'])

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []

add_thread(st.session_state['thread_id'])  

st.sidebar.title('Langgraph Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id) 
        temp = []
        for message in messages:
            if isinstance(message, HumanMessage):
                role='user'     
            else:
                role='assistant'  
            temp.append({'role': role, 'content': message.content})    
        st.session_state['message_history'] = temp

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):                
        st.markdown(message['content'])

user_input = st.chat_input("Type your message here...")        

if user_input:
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)

    CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

    with st.chat_message('assistant'):
        def ai_only():
            for msg,metadata in chatbot.stream(
                {'messages':[HumanMessage(content=user_input)]},
                config = CONFIG,
                stream_mode = 'messages'
            ):
                if isinstance(msg, AIMessage):
                    yield msg.content
        ai_msg=st.write_stream(ai_only())
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_msg})    
                




