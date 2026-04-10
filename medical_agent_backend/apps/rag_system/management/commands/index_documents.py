"""
Django management command to index medical guidelines into ChromaDB vector store
Usage: python manage.py index_documents
"""

from django.core.management.base import BaseCommand
from django.conf import settings
import logging
from pathlib import Path

from apps.rag_system.services.document_loader import DocumentLoader
from apps.rag_system.services.vector_store import VectorStore
from apps.rag_system.services.embedder import DocumentEmbedder

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Index medical guidelines into ChromaDB vector store'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Reset the vector store before indexing',
        )
        parser.add_argument(
            '--file',
            type=str,
            help='Index a specific file only',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Initializing services...'))
        
        # Initialize services
        loader = DocumentLoader()
        vector_store = VectorStore()
        embedder = DocumentEmbedder()
        
        # Reset if requested
        if options['reset']:
            self.stdout.write(self.style.WARNING('Resetting vector store...'))
            vector_store.reset()
        
        # Get files to index
        guidelines_dir = loader.documents_dir
        if options['file']:
            txt_files = [guidelines_dir / options['file']]
            if not txt_files[0].exists():
                self.stdout.write(self.style.ERROR(f'File not found: {options["file"]}'))
                return
        else:
            txt_files = list(guidelines_dir.glob("*.txt"))
        
        if not txt_files:
            self.stdout.write(self.style.WARNING(f'No TXT files found in {guidelines_dir}'))
            return
        
        self.stdout.write(self.style.SUCCESS(f'Found {len(txt_files)} guideline files to index'))
        
        total_chunks = 0
        indexed_files = 0
        
        for txt_file in txt_files:
            try:
                self.stdout.write(f'Indexing {txt_file.name}...')
                
                # Load document
                document = loader.load_text_file(str(txt_file))
                
                if not document.get('chunks'):
                    self.stdout.write(self.style.WARNING(f'No chunks found in {txt_file.name}'))
                    continue
                
                # Generate embeddings
                self.stdout.write(f'  Generating embeddings for {len(document["chunks"])} chunks...')
                # Use embed_document_chunks which expects a document dict with 'chunks' key
                embedded_doc = embedder.embed_document_chunks(document, normalize=True)
                document['embeddings'] = embedded_doc['embeddings']
                
                # Add to vector store
                ids = vector_store.add_document(document)
                
                total_chunks += len(ids)
                indexed_files += 1
                
                self.stdout.write(self.style.SUCCESS(f'  ✓ Indexed {txt_file.name}: {len(ids)} chunks'))
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error indexing {txt_file.name}: {e}'))
                logger.error(f"Error indexing {txt_file.name}: {e}", exc_info=True)
        
        self.stdout.write('=' * 80)
        self.stdout.write(self.style.SUCCESS(f'Indexing complete!'))
        self.stdout.write(self.style.SUCCESS(f'Total files indexed: {indexed_files}'))
        self.stdout.write(self.style.SUCCESS(f'Total chunks indexed: {total_chunks}'))
        self.stdout.write('=' * 80)
        
        # Get collection stats
        stats = vector_store.get_collection_info()
        self.stdout.write(f'Collection stats: {stats}')

