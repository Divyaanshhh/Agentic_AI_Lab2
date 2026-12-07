"""
Lab 2: OpenAI API Integration with Python for Chat Completions
Practical Example: StudyBuddy AI — An Exam & Concept Tutor Assistant.

Uses the official `openai` Python SDK configured with Google Gemini's
OpenAI-compatible Chat Completions endpoint so the code follows standard
OpenAI SDK patterns while authenticating with `GEMINI_API_KEY`.
"""

from __future__ import annotations

import os
from typing import Dict, List, Optional

from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

GEMINI_OPENAI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_MODEL = "gemini-3.5-flash-lite"

DEFAULT_SYSTEM_PROMPT = (
    "You are StudyBuddy AI, a clear, encouraging, and structured computer science "
    "and AI tutor. Explain concepts concisely with real-world analogies, short "
    "examples, and check-for-understanding questions when helpful."
)


def load_api_key(env_var: str = "GEMINI_API_KEY") -> str:
    """
    Load the API key securely from Google Colab Secrets (if running in Colab)
    or from local environment variables / .env file.
    """
    # 1. Try Google Colab Secrets when running inside Google Colab
    try:
        from google.colab import userdata  # type: ignore

        secret = userdata.get(env_var)
        if secret and secret.strip():
            return secret.strip()
    except ImportError:
        pass
    except Exception:
        # Colab userdata may raise SecretNotFoundError if not configured
        pass

    # 2. Load from local .env file and OS environment variables
    load_dotenv()
    api_key = os.getenv(env_var, "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        raise ValueError(
            f"{env_var} is not set. Add it to Google Colab Secrets or your local .env file."
        )
    return api_key


def create_client(api_key: Optional[str] = None) -> OpenAI:
    """Initialize an OpenAI SDK client pointed at Gemini's OpenAI-compatible API."""
    resolved_key = api_key if api_key is not None else load_api_key()
    return OpenAI(
        api_key=resolved_key,
        base_url=GEMINI_OPENAI_BASE_URL,
    )


def ask_single_turn(
    client: OpenAI,
    user_query: str,
    system_prompt: str = DEFAULT_SYSTEM_PROMPT,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.4,
) -> str:
    """
    Execute a stateless single-turn chat completion request with exception handling.
    Each call is independent and retains no memory of previous queries.
    """
    messages: List[Dict[str, str]] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_query},
    ]
    return _safe_chat_completion(client, messages, model=model, temperature=temperature)


class StudyBuddyAssistant:
    """
    Stateful multi-turn AI assistant that maintains conversational memory
    across turns using a bounded message history.
    """

    def __init__(
        self,
        client: OpenAI,
        system_prompt: str = DEFAULT_SYSTEM_PROMPT,
        model: str = DEFAULT_MODEL,
        max_history_turns: int = 10,
        temperature: float = 0.4,
    ) -> None:
        self.client = client
        self.system_prompt = system_prompt
        self.model = model
        self.max_history_turns = max_history_turns
        self.temperature = temperature
        self.history: List[Dict[str, str]] = [
            {"role": "system", "content": self.system_prompt}
        ]

    def chat(self, user_message: str) -> str:
        """Send a user message, append the reply to memory, and return the response."""
        self.history.append({"role": "user", "content": user_message})
        reply = _safe_chat_completion(
            self.client,
            self.history,
            model=self.model,
            temperature=self.temperature,
        )

        # Only persist assistant reply if the API call succeeded
        if not reply.startswith("[Error]"):
            self.history.append({"role": "assistant", "content": reply})
            self._trim_history()
        else:
            # Remove the failed user turn so history stays clean
            self.history.pop()
        return reply

    def reset_memory(self) -> None:
        """Clear conversation history while keeping the system prompt."""
        self.history = [{"role": "system", "content": self.system_prompt}]

    def get_turn_count(self) -> int:
        """Return the number of completed user-assistant exchanges."""
        return sum(1 for msg in self.history if msg["role"] == "user")

    def _trim_history(self) -> None:
        """Keep the system prompt plus the most recent `max_history_turns` pairs."""
        max_messages = 1 + (self.max_history_turns * 2)
        if len(self.history) > max_messages:
            self.history = [self.history[0]] + self.history[-(self.max_history_turns * 2) :]


def _safe_chat_completion(
    client: OpenAI,
    messages: List[Dict[str, str]],
    model: str,
    temperature: float,
) -> str:
    """Call `client.chat.completions.create` with structured exception handling."""
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
        )
        content = response.choices[0].message.content
        return content.strip() if content else ""
    except AuthenticationError as exc:
        return f"[Error] Authentication failed (check your API key): {exc}"
    except RateLimitError as exc:
        return f"[Error] Rate limit exceeded (wait and retry): {exc}"
    except APIConnectionError as exc:
        return f"[Error] Network connection error: {exc}"
    except APIError as exc:
        return f"[Error] API error returned by server: {exc}"
    except Exception as exc:
        return f"[Error] Unexpected error: {exc}"


if __name__ == "__main__":
    assistant_client = create_client()

    print("=== 1. Single-Turn Chat Completion ===")
    single_reply = ask_single_turn(
        assistant_client,
        "In 3 bullet points, explain the difference between supervised and unsupervised learning.",
    )
    print(single_reply)

    print("\n=== 2. Multi-Turn Conversation with Memory ===")
    buddy = StudyBuddyAssistant(assistant_client)
    print("User: Hi! I'm preparing for my Agentic AI exam on RAG and embeddings.")
    print("Assistant:", buddy.chat("Hi! I'm preparing for my Agentic AI exam on RAG and embeddings."))

    print("\nUser: Give me a 3-question mini quiz on the topics I just mentioned.")
    print("Assistant:", buddy.chat("Give me a 3-question mini quiz on the topics I just mentioned."))
