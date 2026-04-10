"""Legacy AI engine services package.

This package intentionally avoids eager imports so Django can initialize
without triggering circular dependencies between refactored and legacy modules.
"""

__all__ = ["DicomProcessorService", "HybridVisionSystem", "VisionAnalysisService"]
