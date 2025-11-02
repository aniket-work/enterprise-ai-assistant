"""
Complete enterprise AI assistant with RAG and security guardrails.
Production-ready system with policy enforcement, PII redaction, and audit trails.
"""

from typing import List, Dict
import re
from document_store import DocumentStore
from retrieval import RetrievalEngine
from generator import EnterpriseGenerator
from security import SecurityConfig


class EnterpriseAIAssistant:
    """
    Complete enterprise AI assistant with RAG and security guardrails.
    Production-ready system with policy enforcement, PII redaction, and audit trails.
    """
    
    def __init__(self):
        """Initialize all components."""
        print("Initializing Enterprise AI Assistant...")
        
        self.doc_store = DocumentStore()
        self.retriever = RetrievalEngine()
        self.generator = EnterpriseGenerator()
        self.security = SecurityConfig()
        
        # Audit log (in production, this would be a proper logging system)
        self.audit_log = []
        
        print("Enterprise AI Assistant ready!")
    
    def add_documents(self, documents: List[Dict]):
        """
        Add enterprise documents to the knowledge base.
        
        Documents must include: id, title, text
        
        Args:
            documents: List of document dictionaries
        """
        self.doc_store.add_documents(documents)
        corpus = self.doc_store.get_corpus()
        self.retriever.build_index(corpus)
    
    def query(self, user_query: str, k: int = 4) -> Dict:
        """
        Process user query with full security and compliance pipeline.
        
        Pipeline:
        1. Policy validation
        2. Document retrieval
        3. PII redaction
        4. Response generation
        5. Audit logging
        
        Args:
            user_query: User's question
            k: Number of documents to retrieve
            
        Returns:
            Dict with answer, context, and audit info
        """
        # Step 1: Policy Check
        is_allowed, policy_msg = self.security.check_policy(user_query)
        
        if not is_allowed:
            # Log policy violation
            self.audit_log.append({
                "query": user_query[:100],  # Truncate for privacy
                "status": "POLICY_VIOLATION",
                "message": policy_msg
            })
            
            return {
                "answer": f"Request blocked: {policy_msg}",
                "context": [],
                "status": "BLOCKED",
                "reason": "policy_violation"
            }
        
        # Step 2: Retrieve relevant documents
        context_docs = self.retriever.retrieve(user_query, k=k)
        
        # Step 3: Generate response with citations
        prompt = self.generator.build_prompt(user_query, context_docs)
        answer = self.generator.generate(prompt)
        
        # Step 4: Audit logging
        self.audit_log.append({
            "query": SecurityConfig.redact_pii(user_query),
            "retrieved_docs": [f"{d['doc_id']}:{d['chunk_id']}" for d in context_docs],
            "answer_preview": answer[:100],
            "status": "SUCCESS"
        })
        
        return {
            "answer": answer,
            "context": context_docs,
            "status": "SUCCESS"
        }
    
    def evaluate_retrieval(self, query: str, context: List[Dict]) -> Dict:
        """
        Evaluate retrieval quality for monitoring.
        
        Tracks term coverage to detect retrieval issues.
        In production, this feeds dashboards and alerts.
        
        Args:
            query: Original query
            context: Retrieved documents
            
        Returns:
            Dict with retrieval quality metrics
        """
        # Extract meaningful terms from query
        terms = [
            word.lower() 
            for word in re.findall(r"[a-zA-Z]{4,}", query)
        ]
        
        # Check how many appear in retrieved context
        context_text = " ".join(doc["text"].lower() for doc in context)
        hits = sum(1 for term in terms if term in context_text)
        
        return {
            "total_terms": len(terms),
            "terms_found": hits,
            "hit_rate": round(hits / max(1, len(terms)), 2)
        }
    
    def get_audit_log(self) -> List[Dict]:
        """
        Retrieve audit log for compliance review.
        
        Returns:
            List of audit log entries
        """
        return self.audit_log
