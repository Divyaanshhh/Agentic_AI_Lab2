# Lab 2 Test Results & Verification

**Model Used:** `gemini-3.5-flash-lite` (via `https://generativelanguage.googleapis.com/v1beta/openai/`)  
**Notebook:** `Lab2_OpenAI_Chat_Completions/notebooks/Lab2_OpenAI_Chat_Completions.ipynb`  
**Raw JSON Log:** `Lab2_OpenAI_Chat_Completions/outputs/sample_conversation_log.json`

---

## Test 1: Secure Credential Loading
- **Method:** `load_api_key("GEMINI_API_KEY")`
- **Behavior:** Checks Google Colab `userdata` first, then falls back to `.env` / environment variables via `python-dotenv`.
- **Result:** Passed — `OpenAI` client initialized without hardcoding any credentials.

## Test 2: Single-Turn Chat Completion (Stateless)
- **Query:** `"Explain Retrieval-Augmented Generation (RAG) in 3 bullet points using a library analogy."`
- **Result:** Passed — Returned a structured 3-bullet library analogy (The Problem / The Retrieval / The Generation) plus a check-for-understanding question.

## Test 3: Multi-Turn Conversation with Memory (Stateful)
- **Turn 1:** `"Hi! I am preparing for my Agentic AI exam on vector embeddings and cosine similarity."`
  - **Result:** Assistant explained both topics with analogies and exam takeaways.
- **Turn 2:** `"Give me a 2-question quick quiz based on the two topics I just mentioned."`
  - **Result:** Assistant recalled both topics from `self.history` and generated a 2-question multiple-choice quiz on Vector Embeddings and Cosine Similarity.
- **Turn 3:** `"My answers: 1) Embeddings turn text into numbers; 2) Cosine similarity measures angle. How did I do?"`
  - **Result:** Assistant evaluated both answers against Q1 and Q2 from Turn 2 and provided targeted feedback.

## Test 4: Exception Handling (Invalid API Key)
- **Setup:** `OpenAI(api_key="invalid_test_key", base_url=GEMINI_OPENAI_BASE_URL)`
- **Result:** Passed — Caught the API error cleanly and returned `[Error] API error: Error code: 400` without crashing.
