import json
import os
from typing import List, Dict

class RAGEngine:
    def __init__(self, kb_path: str = "backend/knowledge_base.json"):
        self.kb_path = kb_path
        self.knowledge_base = self._load_kb()

    def _load_kb(self) -> List[Dict]:
        """Loads the JSON knowledge base."""
        if not os.path.exists(self.kb_path):
            # Fallback for when running from root
            self.kb_path = "knowledge_base.json" 
            if not os.path.exists(self.kb_path):
                print(f"Error: Knowledge base not found at {self.kb_path}")
                return []
        
        with open(self.kb_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Simple keyword-weighted retrieval simulation.
        In production, replace this with Vector Search (e.g., ChromaDB).
        """
        query_terms = query.lower().split()
        scored_docs = []

        for doc in self.knowledge_base:
            score = 0
            content_lower = doc['content'].lower()
            title_lower = doc['title'].lower()

            for term in query_terms:
                if len(term) < 3: continue # Skip short words
                
                if term in title_lower:
                    score += 5  # High weight for title match
                elif term in content_lower:
                    score += 1  # Base weight for content match
            
            if score > 0:
                scored_docs.append({"doc": doc, "score": score})

        # Sort by score desc
        scored_docs.sort(key=lambda x: x["score"], reverse=True)
        
        # Return top K docs
        return [item["doc"] for item in scored_docs[:top_k]]

    def format_context(self, docs: List[Dict]) -> str:
        """Formats retrieved docs into a string for the LLM."""
        context_str = ""
        for doc in docs:
            context_str += f"[Source: {doc['title']}]\n{doc['content']}\n\n"
        return context_str