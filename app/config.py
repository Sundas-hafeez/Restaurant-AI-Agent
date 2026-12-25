"""Settings from environment variables or Streamlit secrets."""
import os

from dotenv import load_dotenv

load_dotenv()


def setting(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value:
        return value.strip()
    try:
        import streamlit as st

        return str(st.secrets.get(name, default)).strip()
    except Exception:
        return default


LLM_API_KEY = setting("LLM_API_KEY")
LLM_BASE_URL = setting("LLM_BASE_URL", "https://api.groq.com/openai/v1")
LLM_MODEL = setting("LLM_MODEL", "openai/gpt-oss-20b")
