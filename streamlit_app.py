"""Chat screen with history and automatic retry."""
import asyncio

import streamlit as st

from app.agent import agent

st.title("🍽️ Saffron Courtyard")

if "chat" not in st.session_state:
    st.session_state.chat = []
    st.session_state.history = []
    st.session_state.loop = asyncio.new_event_loop()

def ask(question):
    # The model sometimes sends a badly formed tool call, so try again.
    for attempt in range(3):
        try:
            return st.session_state.loop.run_until_complete(
                agent.run(question, message_history=st.session_state.history)
            )
        except Exception as error:
            if attempt == 2 or "tool_use_failed" not in str(error):
                raise


for role, text in st.session_state.chat:
    st.chat_message(role).write(text)

if question := st.chat_input("Ask, order, book or complain..."):
    st.chat_message("user").write(question)
    try:
        result = ask(question)
        answer = result.output
        st.session_state.history = result.all_messages()
    except Exception as error:
        print(error)
        answer = "Sorry, something went wrong. Please try again."
    st.chat_message("assistant").write(answer)
    st.session_state.chat += [("user", question), ("assistant", answer)]
