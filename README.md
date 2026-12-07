# Lab 2: OpenAI API Integration with Python for Chat Completions

## Objectives
- Implement a practical AI assistant (**StudyBuddy AI — Exam & Concept Tutor**) using Python and the `openai` SDK.
- Configure API credentials securely using **Google Colab Secrets** (`google.colab.userdata`) or local **environment variables / `.env` files** (`python-dotenv`).
- Implement both **single-turn** (stateless) and **multi-turn** (stateful) conversations.
- Incorporate **conversational memory** with a bounded history window and **basic exception handling** (`AuthenticationError`, `RateLimitError`, `APIConnectionError`, `APIError`).
- Test the assistant with diverse user queries and document the results.

---

## Folder Structure
```text
Agentic_AI_LCA2/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
└── Lab2_OpenAI_Chat_Completions/
    ├── docs/
    │   └── test_results.md
    ├── gpt_configuration/
    │   └── system_prompt.md
    ├── notebooks/
    │   └── Lab2_OpenAI_Chat_Completions.ipynb
    ├── outputs/
    │   └── sample_conversation_log.json
    ├── screenshots/
    └── src/
        └── study_buddy_assistant.py
```

---

## Implementation Steps
1. **Secure Credential Configuration:** `load_api_key()` checks `google.colab.userdata` first (for Google Colab) and falls back to `python-dotenv` + `os.getenv("GEMINI_API_KEY")` locally.
2. **OpenAI SDK Client Setup:** `create_client()` initializes `OpenAI(api_key=..., base_url="https://generativelanguage.googleapis.com/v1beta/openai/")` so standard `client.chat.completions.create(...)` calls work seamlessly with a Gemini API key.
3. **Single-Turn Chat Completion:** `ask_single_turn()` sends a stateless `[system, user]` message list for one-off queries.
4. **Multi-Turn Conversational Memory:** `StudyBuddyAssistant` maintains `self.history` across turns, automatically trims older turns beyond `max_history_turns`, and supports `reset_memory()`.
5. **Exception Handling:** `_safe_chat_completion()` catches `AuthenticationError`, `RateLimitError`, `APIConnectionError`, `APIError`, and unexpected exceptions cleanly without crashing or corrupting conversation history.

---

## Execution Procedure

### Option A: Local Execution (Python / Jupyter)
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create your local `.env` file (never commit it):
   ```bash
   cp .env.example .env
   # Edit .env and set GEMINI_API_KEY=your_actual_key
   ```
3. Run the Python module:
   ```bash
   python3 Lab2_OpenAI_Chat_Completions/src/study_buddy_assistant.py
   ```
4. Or open and run `Lab2_OpenAI_Chat_Completions/notebooks/Lab2_OpenAI_Chat_Completions.ipynb` in Jupyter / VS Code.

### Option B: Google Colab
1. Open `Lab2_OpenAI_Chat_Completions/notebooks/Lab2_OpenAI_Chat_Completions.ipynb` in Google Colab.
2. Add `GEMINI_API_KEY` in **Colab Secrets** (the key icon on the left sidebar) and enable notebook access.
3. Run all cells sequentially.

---

## Learning Outcomes
- Hands-on experience integrating the `openai` Python SDK (`chat.completions.create`) with an OpenAI-compatible LLM endpoint.
- Understanding the difference between stateless single-turn prompts and stateful multi-turn conversations using message history arrays.
- Applying secure secret management practices (`.gitignore`, `.env`, and Colab Secrets) and resilient error handling in LLM applications.
