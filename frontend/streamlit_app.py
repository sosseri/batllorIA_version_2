import streamlit as st
import requests

BACKEND_URL = "https://batlloria-backend.onrender.com"

def ask_bot(message: str):
    try:
        r = requests.post(f"{BACKEND_URL}/chat", json={"message": message})
        return r.json().get("reply", "Error")
    except Exception as e:
        return f"Request failed: {e}"

st.title("🤖 BatllorIA – Festa Major de Sants")

user_input = st.text_input("Escriu-li alguna cosa al Bot!")
if st.button("Envia"):
    reply = ask_bot(user_input)
    st.markdown(f"**Bot:** {reply}")
