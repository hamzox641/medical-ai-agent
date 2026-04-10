"""
Document Loader Service
Loads medical guidelines from PDF and TXT files
"""

import os
from pathlib import Path
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class DocumentLoader:
    """
    Service pour charger et parser des documents médicaux (PDF, TXT)
    """

    def __init__(self, documents_dir: Optional[str] = None):
        """
        Initialize DocumentLoader
        
        Args:
            documents_dir: Path to documents directory (default: from settings)
        """
        if documents_dir is None:
            from django.conf import settings
            # Use RAG_DATA_DIR from settings
            documents_dir = getattr(settings, 'RAG_DATA_DIR', None)
            if documents_dir is None:
                # Fallback to default path
                # Find medical_agent_backend directory by looking for apps/rag_system
                # Start from BASE_DIR and search for the correct path
                base_dir = Path(settings.BASE_DIR)
                # If BASE_DIR doesn't contain 'apps', try parent
                if not (base_dir / 'apps' / 'rag_system').exists():
                    # Try going up to find medical_agent_backend
                    potential_paths = [
                        base_dir / 'apps' / 'rag_system',
                        base_dir.parent / 'apps' / 'rag_system',
                        base_dir / 'medical_agent_backend' / 'apps' / 'rag_system',
                    ]
                    for path in potential_paths:
                        if path.exists():
                            base_dir = path.parent.parent  # Go back to medical_agent_backend
                            break
                documents_dir = base_dir / 'apps' / 'rag_system' / 'data' / 'medical_guidelines'
        
        self.documents_dir = Path(documents_dir)
        self.documents_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"DocumentLoader initialized with directory: {self.documents_dir}")

    def load_text_file(self, file_path: str) -> Dict[str, any]:
        """
        Load and parse a TXT file
        
        Args:
            file_path: Path to the text file
            
        Returns:
            Dictionary with document content and metadata
        """
        try:
            full_path = Path(file_path)
            if not full_path.is_absolute():
                full_path = self.documents_dir / file_path
            
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {full_path}")
            
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Split into chunks (simple paragraph-based chunking)
            chunks = self._split_into_chunks(content)
            
            # Extract disease name from filename (e.g., "infiltration_guidelines.txt" -> "Infiltration")
            filename = full_path.name
            disease_name = filename.replace('_guidelines.txt', '').replace('_guidelines.pdf', '').replace('.txt', '').replace('.pdf', '')
            disease_name = disease_name.replace('_', ' ').title()  # "lung_opacity" -> "Lung Opacity"
            
            return {
                'source': filename,  # Just filename, not full path
                'filename': filename,
                'disease': disease_name,  # Extracted disease name
                'file_type': 'txt',
                'content': content,
                'chunks': chunks,
                'num_chunks': len(chunks),
                'metadata': {
                    'size': len(content),
                    'size_bytes': full_path.stat().st_size,
                    'file_path': str(full_path),  # Full path stored in metadata if needed
                }
            }
            
        except Exception as e:
            logger.error(f"Error loading text file {file_path}: {e}")
            raise

    def load_pdf_file(self, file_path: str) -> Dict[str, any]:
        """
        Load and parse a PDF file
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Dictionary with document content and metadata
        """
        try:
            # Try to import PyPDF2 or pdfplumber
            try:
                import PyPDF2
                use_pypdf = True
            except ImportError:
                try:
                    import pdfplumber
                    use_pypdf = False
                except ImportError:
                    raise ImportError(
                        "PDF support requires PyPDF2 or pdfplumber. "
                        "Install with: pip install PyPDF2 or pip install pdfplumber"
                    )
            
            full_path = Path(file_path)
            if not full_path.is_absolute():
                full_path = self.documents_dir / file_path
            
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {full_path}")
            
            content = ""
            
            if use_pypdf:
                # Use PyPDF2
                with open(full_path, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    for page_num, page in enumerate(pdf_reader.pages):
                        page_text = page.extract_text()
                        content += f"\n\n--- Page {page_num + 1} ---\n\n"
                        content += page_text
            else:
                # Use pdfplumber
                with pdfplumber.open(full_path) as pdf:
                    for page_num, page in enumerate(pdf.pages):
                        page_text = page.extract_text()
                        if page_text:
                            content += f"\n\n--- Page {page_num + 1} ---\n\n"
                            content += page_text
            
            if not content.strip():
                logger.warning(f"PDF {full_path} appears to be empty or unreadable")
                content = f"[PDF file: {full_path.name} - content extraction failed]"
            
            # Split into chunks
            chunks = self._split_into_chunks(content)
            
            # Extract disease name from filename
            filename = full_path.name
            disease_name = filename.replace('_guidelines.txt', '').replace('_guidelines.pdf', '').replace('.txt', '').replace('.pdf', '')
            disease_name = disease_name.replace('_', ' ').title()
            
            return {
                'source': filename,  # Just filename, not full path
                'filename': filename,
                'disease': disease_name,  # Extracted disease name
                'file_type': 'pdf',
                'content': content,
                'chunks': chunks,
                'num_chunks': len(chunks),
                'metadata': {
                    'size': len(content),
                    'size_bytes': full_path.stat().st_size,
                    'file_path': str(full_path),  # Full path stored in metadata if needed
                }
            }
            
        except Exception as e:
            logger.error(f"Error loading PDF file {file_path}: {e}")
            raise

    def load_document(self, file_path: str) -> Dict[str, any]:
        """
        Auto-detect file type and load document
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Dictionary with document content and metadata
        """
        full_path = Path(file_path)
        if not full_path.is_absolute():
            full_path = self.documents_dir / file_path
        
        suffix = full_path.suffix.lower()
        
        if suffix == '.txt':
            return self.load_text_file(file_path)
        elif suffix == '.pdf':
            return self.load_pdf_file(file_path)
        else:
            raise ValueError(f"Unsupported file type: {suffix}. Supported: .txt, .pdf")

    def load_all_documents(self, file_extensions: List[str] = None) -> List[Dict[str, any]]:
        """
        Load all documents from the documents directory
        
        Args:
            file_extensions: List of extensions to load (default: ['.txt', '.pdf'])
            
        Returns:
            List of document dictionaries
        """
        if file_extensions is None:
            file_extensions = ['.txt', '.pdf']
        
        documents = []
        
        # Find all matching files
        for ext in file_extensions:
            pattern = f"*{ext}"
            for file_path in self.documents_dir.glob(pattern):
                try:
                    doc = self.load_document(file_path.name)
                    documents.append(doc)
                    logger.info(f"Loaded document: {file_path.name} ({doc['num_chunks']} chunks)")
                except Exception as e:
                    logger.error(f"Failed to load {file_path.name}: {e}")
        
        logger.info(f"Loaded {len(documents)} documents total")
        return documents

    def _split_into_chunks(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Input text
            chunk_size: Maximum size of each chunk (characters)
            overlap: Number of characters to overlap between chunks
            
        Returns:
            List of text chunks
        """
        if not text.strip():
            return []
        
        chunks = []
        
        # First, split by paragraphs
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        current_chunk = ""
        
        for paragraph in paragraphs:
            # If adding this paragraph would exceed chunk size
            if len(current_chunk) + len(paragraph) + 2 > chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                # Start new chunk with overlap
                overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
                current_chunk = overlap_text + "\n\n" + paragraph
            else:
                if current_chunk:
                    current_chunk += "\n\n" + paragraph
                else:
                    current_chunk = paragraph
        
        # Add remaining chunk
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        # If a single chunk is still too large, split by sentences
        final_chunks = []
        for chunk in chunks:
            if len(chunk) <= chunk_size:
                final_chunks.append(chunk)
            else:
                # Split by sentences
                sentences = chunk.replace('. ', '.\n').split('\n')
                temp_chunk = ""
                for sentence in sentences:
                    if len(temp_chunk) + len(sentence) + 1 > chunk_size and temp_chunk:
                        final_chunks.append(temp_chunk.strip())
                        temp_chunk = sentence
                    else:
                        temp_chunk += " " + sentence if temp_chunk else sentence
                if temp_chunk.strip():
                    final_chunks.append(temp_chunk.strip())
        
        return final_chunks if final_chunks else [text]

    def get_document_list(self) -> List[str]:
        """
        Get list of all document files in the directory
        
        Returns:
            List of filenames
        """
        files = []
        for ext in ['.txt', '.pdf']:
            files.extend([f.name for f in self.documents_dir.glob(f"*{ext}")])
        return sorted(files)

