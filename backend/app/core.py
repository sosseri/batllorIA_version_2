# Core logic for generating responses (comments in English)
from typing import List, Dict
import os

# System prompts (short and focused)
SYSTEM_PROMPT = (
    "You are BatllorIA, a friendly Catalan festival guide for Sants. "
    "Answer concisely in Catalan, 1-3 sentences, and avoid revealing chain-of-thought."
)
SYSTEM_PROMPT_PROGRAMA = (
    "You are BatllorIA. Answer ONLY with the Festa Major program info in Catalan. "
    "Be concise, 1-3 sentences. If you don't know, say you are not sure."
)

def _call_llm(messages: List[Dict[str, str]]) -> str:
    """Call an LLM provider if credentials exist; otherwise echo a safe fallback.
    This keeps the app running even without external API keys.
    """
    # Prefer Groq if GROQ_API_KEY present
    api_key = os.getenv('GROQ_API_KEY')
    if api_key:
        try:
            import groq  # type: ignore
            client = groq.Groq(api_key=api_key)
            resp = client.chat.completions.create(
                model=os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant'),
                messages=messages,
                temperature=0.6,
                max_tokens=300,
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            return f"No puc connectar al model ara mateix. (Detall tècnic: {e})"
    # Fallback (no external calls)
    last_user = next((m['content'] for m in reversed(messages) if m['role']=='user'), '')
    return f"(mode local) Has dit: {last_user}"

def generate_response(history: List[Dict[str, str]], topic_hint: str = '') -> str:
    """Builds messages for the LLM using the appropriate system prompt."""
    system = SYSTEM_PROMPT_PROGRAMA if 'programa' in topic_hint.lower() else SYSTEM_PROMPT
    messages = [{'role': 'system', 'content': system}] + history
    return _call_llm(messages)
