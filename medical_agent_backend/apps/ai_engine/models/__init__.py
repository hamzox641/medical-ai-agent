"""AI model implementations package.

This package intentionally avoids importing heavy ML dependencies at import
time so Django management commands such as ``migrate`` can start without
initializing TorchXRayVision or MONAI.
"""
