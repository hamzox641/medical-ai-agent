#!/usr/bin/env python
"""
Script to index medical guidelines into ChromaDB vector store
Usage: python index_guidelines.py
"""

import os
import sys
import django
from pathlib import Path

# Setup Django
BASE_DIR = Path(__file__).resolve().parents[4]  # Go up to project root
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medical_agent_backend.config.settings')
django.setup()

from apps.rag_system.services.document_loader import DocumentLoader
from apps.rag_system.services.vector_store import VectorStore
from apps.rag_system.services.embedder import DocumentEmbedder
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def index_guidelines():
    """Index all guideline files in the medical_guidelines directory"""
    
    # Initialize services
    logger.info("Initializing services...")
    loader = DocumentLoader()
    vector_store = VectorStore()
    embedder = DocumentEmbedder()
    
    # Get all TXT files
    guidelines_dir = loader.documents_dir
    txt_files = list(guidelines_dir.glob("*.txt"))
    
    if not txt_files:
        logger.warning(f"No TXT files found in {guidelines_dir}")
        return
    
    logger.info(f"Found {len(txt_files)} guideline files to index")
    
    # Reset collection (optional - comment out if you want to keep existing data)
    # logger.info("Resetting vector store...")
    # vector_store.reset()
    
    total_chunks = 0
    indexed_files = 0
    
    for txt_file in txt_files:
        try:
            logger.info(f"Indexing {txt_file.name}...")
            
            # Load document
            document = loader.load_text_file(str(txt_file))
            
            if not document.get('chunks'):
                logger.warning(f"No chunks found in {txt_file.name}")
                continue
            
            # Generate embeddings
            logger.info(f"Generating embeddings for {len(document['chunks'])} chunks...")
            embeddings = embedder.embed_documents(document['chunks'])
            document['embeddings'] = embeddings
            
            # Add to vector store
            ids = vector_store.add_document(document)
            
            total_chunks += len(ids)
            indexed_files += 1
            
            logger.info(f"✅ Indexed {txt_file.name}: {len(ids)} chunks")
            
        except Exception as e:
            logger.error(f"Error indexing {txt_file.name}: {e}", exc_info=True)
    
    logger.info("=" * 80)
    logger.info(f"Indexing complete!")
    logger.info(f"Total files indexed: {indexed_files}")
    logger.info(f"Total chunks indexed: {total_chunks}")
    logger.info("=" * 80)
    
    # Get collection stats
    stats = vector_store.get_collection_info()
    logger.info(f"Collection stats: {stats}")

if __name__ == "__main__":
    index_guidelines()

