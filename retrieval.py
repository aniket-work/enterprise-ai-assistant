"""
FAISS-based semantic search for enterprise documents.
Optimized for accuracy and performance.
"""

from typing import List, Dict
import numpy as np
import torch
from sentence_transformers import SentenceTransformer
import faiss


class RetrievalEngine:
    """
    FAISS-based semantic search for enterprise documents.
    Optimized for accuracy and performance.
    """
    
    def __init__(self, embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize embedding model and FAISS index.
        
        all-MiniLM-L6-v2 chosen for:
        - Fast CPU inference (40ms per query)
        - Good semantic understanding
        - 384-dim vectors (memory efficient)
        - Proven in production deployments
        
        Args:
            embedding_model: HuggingFace model identifier
        """
        print(f"Loading embedding model: {embedding_model}")
        
        device = "cuda" if torch.cuda.is_available() else "cpu"
        self.embedder = SentenceTransformer(embedding_model, device=device)
        self.index = None
        self.corpus = []
        
        print(f"Embedder ready on {device}")
    
    def build_index(self, corpus: List[Dict]):
        """
        Create FAISS index from document corpus.
        
        Uses IndexFlatIP (inner product) for cosine similarity
        with normalized embeddings. Exact search for production accuracy.
        
        Args:
            corpus: List of document chunks with metadata
        """
        self.corpus = corpus
        texts = [chunk["text"] for chunk in corpus]
        
        print(f"Encoding {len(texts)} chunks...")
        
        # Generate normalized embeddings
        vectors = self.embedder.encode(
            texts,
            normalize_embeddings=True,  # For cosine similarity via dot product
            convert_to_numpy=True,
            show_progress_bar=True
        )
        
        # Build FAISS index
        dimension = vectors.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine sim
        self.index.add(vectors.astype('float32'))
        
        print(f"Index built: {len(texts)} vectors, {dimension} dimensions")
    
    def retrieve(self, query: str, k: int = 4) -> List[Dict]:
        """
        Retrieve top-k relevant documents for a query.
        
        Returns documents with similarity scores for ranking.
        k=4 provides good context without overwhelming the LLM.
        
        Args:
            query: User query text
            k: Number of documents to retrieve
            
        Returns:
            List of top-k documents with scores
        """
        if self.index is None:
            raise ValueError("Index not built. Call build_index() first.")
        
        # Encode and normalize query
        query_vector = self.embedder.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True
        ).astype('float32')
        
        # Search index
        scores, indices = self.index.search(query_vector, k)
        
        # Return results with metadata
        results = []
        for score, idx in zip(scores[0], indices[0]):
            doc = self.corpus[idx].copy()
            doc['score'] = float(score)
            results.append(doc)
        
        return results
