"""
Document Embedder Service
Creates semantic embeddings for documents using sentence transformers
"""

import numpy as np
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class DocumentEmbedder:
    """
    Service pour créer des embeddings sémantiques de documents
    Utilise sentence-transformers pour les embeddings
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        device: Optional[str] = None
    ):
        """
        Initialize DocumentEmbedder
        
        Args:
            model_name: Name of the sentence transformer model
            device: Device to use ('cpu', 'cuda', or None for auto-detect)
        """
        self.model_name = model_name
        self.model = None
        self.embedding_dim = None
        self._device = device
        
        logger.info(f"DocumentEmbedder initializing with model: {model_name}")
        self._load_model()

    def _load_model(self):
        """Load the sentence transformer model"""
        try:
            from sentence_transformers import SentenceTransformer
            
            # Determine device
            if self._device is None:
                import torch
                self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            else:
                self.device = self._device
            
            logger.info(f"Loading model on device: {self.device}")
            
            # Load model
            self.model = SentenceTransformer(self.model_name, device=self.device)
            
            # Get embedding dimension
            test_embedding = self.model.encode(["test"], convert_to_numpy=True)
            self.embedding_dim = test_embedding.shape[1]
            
            logger.info(f"[OK] Model loaded: {self.model_name}")
            logger.info(f"  Embedding dimension: {self.embedding_dim}")
            logger.info(f"  Device: {self.device}")
            
        except ImportError:
            logger.error(
                "sentence-transformers not installed. "
                "Install with: pip install sentence-transformers"
            )
            raise ImportError(
                "sentence-transformers is required for DocumentEmbedder. "
                "Install with: pip install sentence-transformers"
            )
        except Exception as e:
            logger.error(f"Error loading embedding model: {e}")
            raise

    def embed_text(self, text: str, normalize: bool = True) -> np.ndarray:
        """
        Create embedding for a single text
        
        Args:
            text: Input text
            normalize: Whether to normalize the embedding vector
            
        Returns:
            Embedding vector as numpy array
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call _load_model() first.")
        
        try:
            embedding = self.model.encode(
                text,
                convert_to_numpy=True,
                normalize_embeddings=normalize,
                show_progress_bar=False
            )
            
            return embedding
            
        except Exception as e:
            logger.error(f"Error creating embedding: {e}")
            raise

    def embed_texts(self, texts: List[str], normalize: bool = True, batch_size: int = 32) -> np.ndarray:
        """
        Create embeddings for multiple texts
        
        Args:
            texts: List of input texts
            normalize: Whether to normalize the embedding vectors
            batch_size: Batch size for processing
            
        Returns:
            Numpy array of shape (num_texts, embedding_dim)
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call _load_model() first.")
        
        if not texts:
            return np.array([])
        
        try:
            embeddings = self.model.encode(
                texts,
                convert_to_numpy=True,
                normalize_embeddings=normalize,
                show_progress_bar=len(texts) > 100,
                batch_size=batch_size
            )
            
            return embeddings
            
        except Exception as e:
            logger.error(f"Error creating embeddings: {e}")
            raise

    def embed_document_chunks(self, document: Dict[str, any], normalize: bool = True) -> Dict[str, any]:
        """
        Create embeddings for all chunks in a document
        
        Args:
            document: Document dictionary with 'chunks' key
            normalize: Whether to normalize the embeddings
            
        Returns:
            Document dictionary with added 'embeddings' key
        """
        if 'chunks' not in document:
            raise ValueError("Document must have 'chunks' key")
        
        chunks = document['chunks']
        if not chunks:
            logger.warning("Document has no chunks to embed")
            document['embeddings'] = []
            return document
        
        logger.info(f"Embedding {len(chunks)} chunks from document: {document.get('filename', 'unknown')}")
        
        # Create embeddings
        embeddings = self.embed_texts(chunks, normalize=normalize)
        
        # Add to document
        document['embeddings'] = embeddings.tolist()  # Convert to list for JSON serialization
        
        logger.info(f"[OK] Created {len(embeddings)} embeddings of dimension {embeddings.shape[1]}")
        
        return document

    def embed_documents(self, documents: List[Dict[str, any]], normalize: bool = True) -> List[Dict[str, any]]:
        """
        Create embeddings for multiple documents
        
        Args:
            documents: List of document dictionaries
            normalize: Whether to normalize the embeddings
            
        Returns:
            List of documents with added 'embeddings' key
        """
        logger.info(f"Embedding {len(documents)} documents...")
        
        embedded_documents = []
        for doc in documents:
            try:
                embedded_doc = self.embed_document_chunks(doc, normalize=normalize)
                embedded_documents.append(embedded_doc)
            except Exception as e:
                doc_name = doc.get('filename', 'unknown') if isinstance(doc, dict) else str(doc)[:50]
                logger.error(f"Error embedding document {doc_name}: {e}")
                # Add document without embeddings
                doc['embeddings'] = []
                embedded_documents.append(doc)
        
        logger.info(f"[OK] Embedded {len(embedded_documents)} documents")
        
        return embedded_documents

    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings produced by this model
        
        Returns:
            Embedding dimension
        """
        if self.embedding_dim is None:
            raise RuntimeError("Model not loaded yet")
        return self.embedding_dim

