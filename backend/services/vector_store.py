"""
Vector Store for semantic search using FAISS
"""
import numpy as np
import faiss
import pickle
import os
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer

from core.config import settings


class VectorStore:
    """FAISS-based vector store for semantic search"""
    
    def __init__(self):
        self.dimension = settings.EMBEDDING_DIMENSION
        self.index_path = settings.FAISS_INDEX_PATH
        self.model = None
        self.index = None
        self.metadata = []
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
    
    def initialize(self):
        """Initialize embedding model and FAISS index"""
        print("Initializing vector store...")
        
        # Load embedding model
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        
        # Try to load existing index
        if os.path.exists(f"{self.index_path}.index"):
            self.load()
        else:
            # Create new index
            self.index = faiss.IndexFlatL2(self.dimension)
            print("Created new FAISS index")
    
    def add_documents(self, texts: List[str], metadata: List[Dict[str, Any]]):
        """
        Add documents to vector store
        
        Args:
            texts: List of text documents
            metadata: List of metadata dicts corresponding to each text
        """
        if not self.model:
            self.initialize()
        
        # Generate embeddings
        embeddings = self.model.encode(texts)
        embeddings = np.array(embeddings).astype('float32')
        
        # Add to index
        self.index.add(embeddings)
        
        # Store metadata
        self.metadata.extend(metadata)
        
        print(f"Added {len(texts)} documents to vector store")
    
    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
        
        Returns:
            List of results with text and metadata
        """
        if not self.index or self.index.ntotal == 0:
            return []
        
        # Ensure query is 2D array
        if len(query_embedding.shape) == 1:
            query_embedding = query_embedding.reshape(1, -1)
        
        query_embedding = query_embedding.astype('float32')
        
        # Search
        distances, indices = self.index.search(query_embedding, min(top_k, self.index.ntotal))
        
        # Prepare results
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.metadata):
                result = {
                    "text": self.metadata[idx].get("text", ""),
                    "metadata": self.metadata[idx],
                    "distance": float(distances[0][i]),
                    "similarity": 1 / (1 + float(distances[0][i]))  # Convert distance to similarity
                }
                results.append(result)
        
        return results
    
    def save(self):
        """Save index and metadata to disk"""
        if self.index:
            faiss.write_index(self.index, f"{self.index_path}.index")
            
            with open(f"{self.index_path}.metadata", "wb") as f:
                pickle.dump(self.metadata, f)
            
            print(f"Saved vector store to {self.index_path}")
    
    def load(self):
        """Load index and metadata from disk"""
        try:
            self.index = faiss.read_index(f"{self.index_path}.index")
            
            with open(f"{self.index_path}.metadata", "rb") as f:
                self.metadata = pickle.load(f)
            
            print(f"Loaded vector store from {self.index_path}")
            print(f"Index contains {self.index.ntotal} vectors")
        
        except Exception as e:
            print(f"Error loading vector store: {e}")
            self.index = faiss.IndexFlatL2(self.dimension)
            self.metadata = []
    
    def clear(self):
        """Clear the index"""
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
        print("Cleared vector store")


# Global vector store instance
vector_store = VectorStore()


async def initialize_vector_store():
    """Initialize vector store on startup"""
    vector_store.initialize()
    
    # Add some sample data if index is empty
    if vector_store.index.ntotal == 0:
        sample_texts = [
            "ARGO float measuring temperature and salinity in the Indian Ocean",
            "BGC-ARGO float with oxygen and chlorophyll sensors in the Arabian Sea",
            "Temperature profiles showing thermocline depth variations",
            "Salinity measurements in the equatorial region",
            "Deep ocean temperature and pressure data from ARGO floats"
        ]
        
        sample_metadata = [
            {"text": text, "type": "sample", "index": i}
            for i, text in enumerate(sample_texts)
        ]
        
        vector_store.add_documents(sample_texts, sample_metadata)
        vector_store.save()
