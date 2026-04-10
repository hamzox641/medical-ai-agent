"""
Django management command to test the full medical AI pipeline
(Vision + Quantum features + RAG)

Usage:
    python manage.py test_full_pipeline
"""

from django.core.management.base import BaseCommand
from django.conf import settings
from pathlib import Path
import logging

from apps.ai_engine.services.vision_analyzer import HybridVisionSystem
from apps.rag_system.services.retriever import DocumentRetriever

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Test the full medical AI pipeline (Vision + Quantum + RAG)'

    def handle(self, *args, **options):
        """Main command handler"""
        
        self.stdout.write(self.style.SUCCESS(
            "\n" + "=" * 80 + "\n"
            "🧪 FULL MEDICAL AI PIPELINE TEST\n"
            "=" * 80 + "\n"
        ))
        
        # Get BASE_DIR and sample_images path
        BASE_DIR = Path(settings.BASE_DIR)
        sample_images_dir = BASE_DIR / "sample_images"
        
        # Check if directory exists
        if not sample_images_dir.exists():
            self.stdout.write(self.style.WARNING(
                f"⚠️  Directory not found: {sample_images_dir}\n"
                "   Please create the 'sample_images' directory at the project root."
            ))
            return
        
        # Find all .dcm and .npy files
        dicom_files = list(sample_images_dir.glob("*.dcm"))
        npy_files = list(sample_images_dir.glob("*.npy"))
        all_files = dicom_files + npy_files
        
        if not all_files:
            self.stdout.write(self.style.WARNING(
                f"⚠️  No DICOM (.dcm) or NPY (.npy) files found in: {sample_images_dir}\n"
                "   Please add test images to this directory."
            ))
            return
        
        self.stdout.write(
            f"📁 Found {len(all_files)} file(s) to process:\n"
            f"   • {len(dicom_files)} DICOM file(s)\n"
            f"   • {len(npy_files)} NPY file(s)\n\n"
        )
        
        # Initialize services
        self.stdout.write("🔧 Initializing services...")
        try:
            vision_system = HybridVisionSystem()
            retriever = DocumentRetriever()
            self.stdout.write(self.style.SUCCESS("   [OK] Services initialized\n"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(
                f"   ✗ Error initializing services: {e}\n"
            ))
            logger.exception("Error initializing services")
            return
        
        # Process each file
        for idx, file_path in enumerate(all_files, 1):
            self.stdout.write("\n" + "=" * 80)
            self.stdout.write(self.style.SUCCESS(
                f"📄 FILE {idx}/{len(all_files)}: {file_path.name}"
            ))
            self.stdout.write("=" * 80 + "\n")
            
            try:
                # 1. Vision Analysis
                self.stdout.write("🔍 Running vision analysis...")
                vision_results = vision_system.analyze(str(file_path))
                
                # 2. Print concise summary
                self._print_vision_summary(vision_results, file_path.name)
                
                # 3. Verify new fields
                self._verify_new_fields(vision_results)
                
                # 4. Build RAG query
                rag_query = self._build_rag_query(vision_results)
                self.stdout.write(f"\n📚 RAG Query: {rag_query}\n")
                
                # 5. Retrieve relevant passages
                self.stdout.write("🔎 Retrieving relevant guidelines...")
                rag_results = retriever.retrieve(query=rag_query, n_results=3)
                
                # 6. Print RAG results
                self._print_rag_results(rag_results)
                
                self.stdout.write(self.style.SUCCESS(
                    f"\n[OK] Successfully processed: {file_path.name}\n"
                ))
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(
                    f"\n❌ Error processing {file_path.name}: {e}\n"
                ))
                logger.exception(f"Error processing {file_path.name}")
                continue
        
        # Final summary
        self.stdout.write("\n" + "=" * 80)
        self.stdout.write(self.style.SUCCESS(
            "[OK] PIPELINE TEST COMPLETE"
        ))
        self.stdout.write("=" * 80 + "\n")
    
    def _print_vision_summary(self, results: dict, filename: str):
        """Print concise vision analysis summary"""
        
        classification = results.get('classification', {})
        segmentation = results.get('segmentation', {})
        risk_score = results.get('risk_score', 0)
        interpretation = results.get('interpretation', 'N/A')
        viz_path = results.get('visualization_path', 'N/A')
        
        self.stdout.write("\n📊 VISION ANALYSIS SUMMARY:")
        self.stdout.write(f"   • File: {filename}")
        self.stdout.write(
            f"   • Top Pathology: {classification.get('top_pathology', 'N/A')} "
            f"(confidence: {classification.get('top_confidence', 0):.3f})"
        )
        self.stdout.write(
            f"   • Nodules: {segmentation.get('num_nodules', 0)} "
            f"(affected area: {segmentation.get('nodule_percentage', 0):.2f}%)"
        )
        self.stdout.write(f"   • Risk Score: {risk_score}/7")
        # Get risk level (may not be directly in results, derive from color if needed)
        risk_level = results.get('risk_level')
        if not risk_level:
            color = results.get('color', 'low')
            color_to_level = {'red': 'HIGH', 'orange': 'MODERATE', 'green': 'LOW'}
            risk_level = color_to_level.get(color, 'LOW')
        self.stdout.write(f"   • Risk Level: {risk_level}")
        self.stdout.write(f"   • Interpretation: {interpretation}")
        self.stdout.write(f"   • Visualization: {viz_path}")
    
    def _verify_new_fields(self, results: dict):
        """Verify and print new feature fields"""
        
        self.stdout.write("\n🔬 QUANTUM FEATURE VERIFICATION:")
        
        # Check fused_features_1536
        fused_1536 = results.get('fused_features_1536')
        if fused_1536:
            self.stdout.write(
                f"   [OK] fused_features_1536: length = {len(fused_1536)}"
            )
        else:
            self.stdout.write(self.style.WARNING(
                "   ⚠ fused_features_1536: NOT FOUND"
            ))
        
        # Check optimized_features_768
        optimized_768 = results.get('optimized_features_768')
        if optimized_768:
            self.stdout.write(
                f"   [OK] optimized_features_768: length = {len(optimized_768)}"
            )
        else:
            self.stdout.write(self.style.WARNING(
                "   ⚠ optimized_features_768: NOT FOUND"
            ))
        
        # Check feature_stats
        feature_stats = results.get('feature_stats', {})
        if feature_stats:
            self.stdout.write(f"   [OK] feature_stats: {len(feature_stats)} keys")
            for key, value in list(feature_stats.items())[:3]:  # Show first 3
                if isinstance(value, (int, float)):
                    self.stdout.write(f"      • {key}: {value:.4f}")
                else:
                    self.stdout.write(f"      • {key}: {value}")
        else:
            self.stdout.write(self.style.WARNING(
                "   ⚠ feature_stats: NOT FOUND"
            ))
        
        # Check optimization_stats
        opt_stats = results.get('optimization_stats', {})
        if opt_stats:
            self.stdout.write(f"   [OK] optimization_stats: {len(opt_stats)} keys")
            variance_retained = opt_stats.get('variance_retained')
            if variance_retained is not None:
                self.stdout.write(
                    f"      • variance_retained: {variance_retained:.4f}"
                )
            reduction_rate = opt_stats.get('reduction_rate')
            if reduction_rate is not None:
                self.stdout.write(
                    f"      • reduction_rate: {reduction_rate:.4f}"
                )
            method = opt_stats.get('method', 'N/A')
            self.stdout.write(f"      • method: {method}")
        else:
            self.stdout.write(self.style.WARNING(
                "   ⚠ optimization_stats: NOT FOUND"
            ))
    
    def _build_rag_query(self, vision_results: dict) -> str:
        """Build RAG query from vision results"""
        
        classification = vision_results.get('classification', {})
        top_pathology = classification.get('top_pathology', 'lung condition')
        
        # Get risk level from color or risk_level
        risk_level = vision_results.get('risk_level')
        if not risk_level:
            color = vision_results.get('color', 'low')
            color_to_level = {
                'red': 'HIGH',
                'orange': 'MODERATE',
                'green': 'LOW'
            }
            risk_level = color_to_level.get(color, 'LOW')
        
        # Build query
        query = (
            f"Evidence-based guidelines for {top_pathology} "
            f"in a patient with risk level {risk_level}"
        )
        
        return query
    
    def _print_rag_results(self, rag_results: dict):
        """Print RAG retrieval results"""
        
        results = rag_results.get('results', [])
        
        if not results:
            self.stdout.write(self.style.WARNING(
                "   ⚠ No relevant passages found"
            ))
            return
        
        self.stdout.write(f"\n📖 RETRIEVED {len(results)} RELEVANT PASSAGE(S):\n")
        
        for idx, result in enumerate(results, 1):
            self.stdout.write(f"\n   [{idx}] Passage:")
            
            # Source
            metadata = result.get('metadata', {})
            source = metadata.get('source', 'Unknown')
            self.stdout.write(f"      • Source: {source}")
            
            # Similarity score
            similarity = result.get('similarity', 0.0)
            self.stdout.write(f"      • Similarity: {similarity:.4f}")
            
            # Content preview (first ~300 characters)
            document = result.get('document', '')
            if document:
                preview = document[:300]
                if len(document) > 300:
                    preview += "..."
                self.stdout.write(f"      • Content preview:\n         {preview}")
            else:
                self.stdout.write(self.style.WARNING(
                    "      • Content: NOT AVAILABLE"
                ))

