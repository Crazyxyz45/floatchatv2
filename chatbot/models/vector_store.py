import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
import pickle
import os
from pathlib import Path

from config.settings import settings

class VectorStore:
    """Vector database for ARGO data metadata and semantic search"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.dimension = 384  # Dimension for all-MiniLM-L6-v2
        self.index = None
        self.metadata = []
        self.index_path = Path(settings.faiss_index_path)
        self.metadata_path = self.index_path / "metadata.pkl"
        
        # Create directory if it doesn't exist
        self.index_path.mkdir(parents=True, exist_ok=True)
        
        # Load existing index if available
        self._load_index()
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """Add documents to vector store"""
        texts = []
        metadata = []
        
        for doc in documents:
            # Create searchable text from document
            text = self._create_searchable_text(doc)
            texts.append(text)
            metadata.append(doc)
        
        # Generate embeddings
        embeddings = self.model.encode(texts)
        
        # Initialize index if needed
        if self.index is None:
            self.index = faiss.IndexFlatIP(self.dimension)
        
        # Add to index
        self.index.add(embeddings.astype('float32'))
        self.metadata.extend(metadata)
        
        # Save index
        self._save_index()
    
    def search(self, query: str, k: int = 10) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        if self.index is None or self.index.ntotal == 0:
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode([query])
        
        # Search
        scores, indices = self.index.search(query_embedding.astype('float32'), k)
        
        # Return results with scores
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.metadata):
                result = self.metadata[idx].copy()
                result['similarity_score'] = float(score)
                results.append(result)
        
        return results
    
    def _create_searchable_text(self, doc: Dict[str, Any]) -> str:
        """Create searchable text from document metadata"""
        text_parts = []
        
        # Add location information
        if 'latitude' in doc and 'longitude' in doc:
            text_parts.append(f"Location: {doc['latitude']:.2f}°N, {doc['longitude']:.2f}°E")
        
        # Add temporal information
        if 'date' in doc:
            text_parts.append(f"Date: {doc['date']}")
        
        # Add parameter information
        parameters = ['temperature', 'salinity', 'pressure', 'oxygen', 'ph', 'chlorophyll']
        for param in parameters:
            if param in doc and doc[param] is not None:
                text_parts.append(f"{param}: {doc[param]}")
        
        # Add float information
        if 'float_id' in doc:
            text_parts.append(f"Float ID: {doc['float_id']}")
        
        # Add depth information
        if 'depth' in doc:
            text_parts.append(f"Depth: {doc['depth']}m")
        
        return " ".join(text_parts)
    
    def _save_index(self):
        """Save FAISS index and metadata"""
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_path / "index.faiss"))
        
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.metadata, f)
    
    def _load_index(self):
        """Load existing FAISS index and metadata"""
        index_file = self.index_path / "index.faiss"
        
        if index_file.exists() and self.metadata_path.exists():
            try:
                self.index = faiss.read_index(str(index_file))
                
                with open(self.metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
                
                print(f"Loaded vector index with {self.index.ntotal} documents")
            except Exception as e:
                print(f"Error loading index: {e}")
                self.index = None
                self.metadata = []
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        return {
            'total_documents': len(self.metadata),
            'index_size': self.index.ntotal if self.index else 0,
            'dimension': self.dimension,
            'model_name': self.model.get_sentence_embedding_dimension()
        }