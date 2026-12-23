import asyncio

import streamlit as st

from app.agent import agent

st.title("🍽️ Saffron Courtyard")

if "chat" not in st.session_state:
    st.session_state.chat = []
    st.session_state.history = []
    st.session_state.loop = asyncio.new_event_loop()

for role, text in st.session_state.chat:
    st.chat_message(role).write(text)

if question := st.chat_input("Ask, order, book or complain..."):
    st.chat_message("user").write(question)
    try:
        result = st.session_state.loop.run_until_complete(
            agent.run(question, message_history=st.session_state.history)
        )
        answer = result.output
        st.session_state.history = result.all_messages()
    except Exception as error:
        print(error)
        answer = "Sorry, something went wrong. Please try again."
    st.chat_message("assistant").write(answer)
    st.session_state.chat += [("user", question), ("assistant", answer)]
