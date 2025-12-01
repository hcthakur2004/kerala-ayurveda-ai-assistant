import os
import requests
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# --- 1. SETUP APP (Crucial Step) ---
app = FastAPI(title="Kerala Ayurveda AI")

# CORS - Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. LOAD RESOURCES ---
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

# Import RAG Engine safely
try:
    from rag_engine import RAGEngine
    # Check for knowledge base file in current or parent directory
    kb_path = "knowledge_base.json"
    if not os.path.exists(kb_path):
        kb_path = "backend/knowledge_base.json"
    
    if os.path.exists(kb_path):
        rag = RAGEngine(kb_path=kb_path)
        print("✅ RAG Engine loaded successfully.")
    else:
        print(f"⚠️ Warning: knowledge_base.json not found at {kb_path}")
        rag = None
except Exception as e:
    print(f"⚠️ Warning: RAG Engine could not load. Error: {e}")
    rag = None

# --- 3. DATA MODELS ---
class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str
    sources: list

# --- 4. API ROUTES ---
@app.get("/")
def home():
    return {"status": "Online", "message": "Kerala Ayurveda API is running"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/chat", response_model=QueryResponse)
async def chat_endpoint(request: QueryRequest):
    # A. Retrieve Documents (if RAG is working)
    if rag:
        retrieved_docs = rag.retrieve(request.query)
        context_text = rag.format_context(retrieved_docs)
        sources = [doc['title'] for doc in retrieved_docs]
    else:
        context_text = "Internal documents not available."
        sources = []
    
    # B. Call Gemini API
    if not API_KEY:
        return QueryResponse(answer="❌ Error: GEMINI_API_KEY is missing in .env file.", sources=[])

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key={API_KEY}"
    
    system_prompt = "You are a helpful assistant for Kerala Ayurveda. Use the provided context to answer."
    full_prompt = f"{system_prompt}\n\nCONTEXT:\n{context_text}\n\nUser Query: {request.query}"
    
    try:
        # Send to Google
        payload = {"contents": [{"parts": [{"text": full_prompt}]}]}
        response = requests.post(url, json=payload, headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            ai_text = response.json()['candidates'][0]['content']['parts'][0]['text']
        else:
            ai_text = f"Error from Google: {response.text}"
            
        return QueryResponse(answer=ai_text, sources=sources)
        
    except Exception as e:
        return QueryResponse(answer=f"Server Connection Error: {str(e)}", sources=[])

# --- 5. STARTUP CODE ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)