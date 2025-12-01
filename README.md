# Kerala Ayurveda Agentic AI Assignment

**Candidate Submission**
* **Role:** Agentic AI Internship
* **Date:** December 2025

## 🚀 Overview
This repository contains a functional **Full-Stack Internal Q&A Tool** built to demonstrate the RAG (Retrieval-Augmented Generation) capabilities requested in the assignment.

Unlike a static script, this solution features:
1.  **Frontend:** A clean, brand-aligned web interface (HTML/Tailwind/JS).
2.  **Backend:** A secure Python/FastAPI server.
3.  **RAG Engine:** A custom retrieval implementation using the provided Kerala Ayurveda corpus.

---

## 📂 Part A: Small RAG Design (The Implementation)

### 1. Architectural Decisions
* **Chunking Strategy:** I pre-processed the Markdown and CSV files into semantic JSON objects.
    * *Markdown:* Split by "Product" or "Concept" headers to preserve context (e.g., Safety warnings stay attached to the product).
    * *CSV:* Converted rows into key-value descriptions to make them searchable.
* **Retrieval Method:** I implemented a **Weighted Keyword Search** in `rag_engine.py`.
    * *Why:* For a small, specific corpus, keyword overlap on specific Sanskrit terms ("Ashwagandha", "Pitta") is often more precise than generic embeddings.
    * *Logic:* Higher weight for Title matches (5x), lower for Content matches (1x).
* **Citations:** The system returns a `sources` array with every response. The System Prompt enforces inline citations using the format `[Source: Document Title]`.

### 2. Function Design
The core logic resides in `backend/main.py` and `rag_engine.py`.
* `retrieve(query)`: Fetches top 3 relevant JSON chunks.
* `format_context(docs)`: Compiles them into a context block.
* `call_gemini(query, context)`: Generates the safe, tone-checked answer.

### 3. Example Query Results (Tested in App)
* **Query:** *"What are the benefits of Ashwagandha?"*
    * **Result:** Correctly retrieves `prod_ashwagandha` chunk.
    * **Output:** Mentions stress resilience and sleep. Includes safety note about pregnancy.
* **Query:** *"Is it safe to take Triphala?"*
    * **Result:** Retrieves `prod_triphala` and `faq_general`.
    * **Output:** Mentions digestive support but adds the disclaimer: "Consult your doctor if pregnant or nursing."

---

## 🧠 Part B: Agentic Workflow & Evaluation (Theoretical Design)

*If we were to expand this Q&A tool into a full content-generation agent:*

### 1. Agent Step Graph
To go from **Brief → Blog Post**, I propose a 4-Agent Workflow:

1.  **The Researcher (Agent):**
    * *Role:* Deconstructs the brief into search queries. Retrieves facts from the Knowledge Base.
    * *Output:* A bulleted list of verified facts + Source IDs.
2.  **The Writer (Agent):**
    * *Role:* Drafts content using the `content_style_and_tone_guide.md`.
    * *Guardrail:* Strict instruction to use "invitational language" (e.g., "may help") vs "absolutist language" (e.g., "will cure").
3.  **The Compliance Officer (Guardrail):**
    * *Role:* Regex/Keyword scan for banned terms ("Cure", "Treat", "Guaranteed"). Checks for presence of mandatory Safety Disclaimer.
    * *Action:* If FAIL, send back to Writer.
4.  **The Editor (Agent):**
    * *Role:* Final polish, formatting (H2/H3), and inserting the citations provided by the Researcher.

### 2. Evaluation Loop
To ship with confidence, I would track:
* **Faithfulness Score:** Does the generated text contain claims NOT found in the retrieved chunks? (Target: 0 hallucinations).
* **Compliance Pass Rate:** What % of drafts pass the "Compliance Officer" on the first try?
* **Golden Set:** A dataset of 20 "Perfect Answers" verified by an Ayurveda expert to benchmark against.

### 3. Two-Week Prioritization Plan
* **Week 1 (Ship):**
    * Robust Ingestion Pipeline (Automate the Markdown -> JSON conversion).
    * The "Compliance Officer" Logic (Safety is the #1 risk).
    * Basic Internal UI (The App in this repo).
* **Week 2 (Ship):**
    * Basic History/Memory (Allow follow-up questions).
    * Feedback Mechanism (Thumbs up/down buttons for internal users to rate answers).
* **Postpone:**
    * Personalized User Accounts (Auth is complex/unnecessary for MVP).
    * Multi-modal inputs (Image recognition).

---

## 🛠️ How to Run This Project

1.  **Backend Setup:**
    ```bash
    cd backend
    pip install -r requirements.txt
    python -m uvicorn main:app --reload
    ```
2.  **Frontend Setup:**
    * Open `frontend/index.html` in any web browser.
3.  **Authentication:**
    * Add your `GEMINI_API_KEY` to `backend/.env`.

---
*Time spent: ~4.5 hours (Architecture, Coding, Documentation).*