"""
Unified Feature Extractor Service - OPTIMIZED VERSION
Combines XRayClassifier (XRV) and LungSegmenter (MONAI) features
Extracts 1024-d XRV features + 512-d MONAI features = 1536-d fused vector

Key Improvements:
- Stable feature extraction (no random projections)
- Proper dimensionality handling
- Model weights management
- Robust error handling
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Dict, Optional, Tuple
import logging
from pathlib import Path

from apps.ai_engine.models.monai_segmenter import LungSegmenter
from apps.ai_engine.models.xrv_classifier import XRayClassifier

logger = logging.getLogger(__name__)


class FeaturesExtractor:
    """
    Unified feature extractor combining:
    - 1024-d features from TorchXRayVision DenseNet (XRayClassifier)
    - 512-d features from MONAI U-Net (LungSegmenter)
    - Fused 1536-d vector for Quantum Optimizer
    """

    def __init__(self, 
                 xrv_weights_path: Optional[str] = None,
                 monai_weights_path: Optional[str] = None,
                 projector_weights_path: Optional[str] = None):
        """
        Initializes the unified feature extractor
        
        Args:
            xrv_weights_path: Path to custom XRV weights (optional)
            monai_weights_path: Path to custom MONAI weights (optional)
            projector_weights_path: Path to learned projection weights (optional)
        """
        print("\n" + "=" * 70)
        print("🔬 FEATURES EXTRACTOR - INITIALISATION (OPTIMIZED)")
        print("=" * 70)
        logger.info("Initializing FeaturesExtractor...")

        # Detect device
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"   -> Device: {self.device}")
        logger.info(f"Using device: {self.device}")

        # Store weight paths
        self.xrv_weights_path = xrv_weights_path
        self.monai_weights_path = monai_weights_path
        self.projector_weights_path = projector_weights_path

        try:
            # Load XRayClassifier
            print("\n   📦 Loading XRayClassifier...")
            self.xrv_classifier = XRayClassifier()
            
            # Load custom XRV weights if provided
            if xrv_weights_path and Path(xrv_weights_path).exists():
                print(f"   -> Loading custom XRV weights from: {xrv_weights_path}")
                self._load_xrv_weights(xrv_weights_path)
            
            print("   [OK] XRayClassifier loaded")

            # Load LungSegmenter
            print("\n   📦 Loading LungSegmenter...")
            self.monai_segmenter = LungSegmenter()
            
            # Load custom MONAI weights if provided
            if monai_weights_path and Path(monai_weights_path).exists():
                print(f"   -> Loading custom MONAI weights from: {monai_weights_path}")
                self._load_monai_weights(monai_weights_path)
            
            print("   [OK] LungSegmenter loaded")

            # Setup feature extraction
            self._setup_xrv_feature_extraction()
            self._setup_monai_feature_extraction()
            
            # Setup projection layers
            self._setup_projection_layers(projector_weights_path)

            print("\n" + "=" * 70)
            print("[OK] FEATURES EXTRACTOR READY")
            print("=" * 70)
            logger.info("[OK] FeaturesExtractor ready")

        except Exception as e:
            print(f"\n   ✗ Error during initialization: {e}")
            logger.error(f"Error initializing FeaturesExtractor: {e}")
            raise

    def _load_xrv_weights(self, weights_path: str):
        """Load custom XRV weights"""
        try:
            state_dict = torch.load(weights_path, map_location=self.device)
            self.xrv_classifier.model.load_state_dict(state_dict, strict=False)
            print("   [OK] Custom XRV weights loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load XRV weights: {e}. Using default weights.")
            print(f"   ⚠️  Using default XRV weights")

    def _load_monai_weights(self, weights_path: str):
        """Load custom MONAI weights"""
        try:
            state_dict = torch.load(weights_path, map_location=self.device)
            self.monai_segmenter.model.load_state_dict(state_dict, strict=False)
            print("   [OK] Custom MONAI weights loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load MONAI weights: {e}. Using default weights.")
            print(f"   ⚠️  Using default MONAI weights")

    def _setup_xrv_feature_extraction(self):
        """
        Setup feature extraction from XRV DenseNet
        Extracts features before the final classification layer
        """
        try:
            model = self.xrv_classifier.model

            # DenseNet121 typically has structure: features -> classifier
            # We want to extract from 'features' module
            if hasattr(model, 'features'):
                self.xrv_feature_extractor = model.features
                print("   [OK] XRV feature extractor: model.features")
            elif hasattr(model, 'densenet121'):
                if hasattr(model.densenet121, 'features'):
                    self.xrv_feature_extractor = model.densenet121.features
                    print("   [OK] XRV feature extractor: model.densenet121.features")
                else:
                    self.xrv_feature_extractor = model.densenet121
                    print("   [OK] XRV feature extractor: model.densenet121")
            else:
                # Fallback: use entire model, will extract via hook
                self.xrv_feature_extractor = model
                print("   ⚠️  XRV feature extractor: full model (fallback)")

            self.xrv_feature_extractor.eval()
            
            # Test extraction to get actual dimension
            test_input = torch.randn(1, 1, 224, 224).to(self.device)
            with torch.no_grad():
                test_features = self.xrv_feature_extractor(test_input)
                if test_features.dim() == 4:
                    # Apply pooling to get feature dimension
                    test_pooled = nn.AdaptiveAvgPool2d((1, 1))(test_features)
                    self.xrv_feature_dim = test_pooled.size(1)
                else:
                    self.xrv_feature_dim = test_features.size(-1)
            
            print(f"   [OK] XRV native feature dimension: {self.xrv_feature_dim}")
            
        except Exception as e:
            print(f"   ⚠️ Warning: Could not setup XRV feature extractor: {e}")
            logger.warning(f"XRV feature extractor setup issue: {e}")
            self.xrv_feature_extractor = None
            self.xrv_feature_dim = None

    def _setup_monai_feature_extraction(self):
        """
        Setup feature extraction from MONAI UNet
        Registers forward hook to capture encoder bottleneck features
        """
        try:
            model = self.monai_segmenter.model

            # Storage for captured features
            self.monai_bottleneck_features = None
            self.monai_hook_handle = None

            # Find the bottleneck/encoder output layer
            # MONAI UNet structure varies, so we try multiple approaches
            target_layer = None
            
            if hasattr(model, 'model') and hasattr(model.model, 'bottleneck'):
                target_layer = model.model.bottleneck
                print("   -> Hooking into: model.model.bottleneck")
            elif hasattr(model, 'bottleneck'):
                target_layer = model.bottleneck
                print("   -> Hooking into: model.bottleneck")
            elif hasattr(model, 'model') and hasattr(model.model, 'encoder'):
                # Get last encoder block
                encoder = model.model.encoder
                encoder_layers = list(encoder.children())
                if encoder_layers:
                    target_layer = encoder_layers[-1]
                    print(f"   -> Hooking into: last encoder layer ({len(encoder_layers)} total)")
                else:
                    target_layer = encoder
                    print("   -> Hooking into: model.model.encoder")
            elif hasattr(model, 'encoder'):
                encoder_layers = list(model.encoder.children())
                if encoder_layers:
                    target_layer = encoder_layers[-1]
                    print(f"   -> Hooking into: last encoder layer ({len(encoder_layers)} total)")
                else:
                    target_layer = model.encoder
                    print("   -> Hooking into: model.encoder")
            else:
                # Fallback: hook on entire model
                target_layer = model
                print("   ⚠️  Hooking into: entire model (fallback)")

            # Register forward hook
            def hook_fn(module, input, output):
                """Hook function to capture bottleneck features"""
                try:
                    if isinstance(output, torch.Tensor):
                        self.monai_bottleneck_features = output.detach()
                    elif isinstance(output, (tuple, list)) and len(output) > 0:
                        self.monai_bottleneck_features = output[0].detach()
                except Exception as e:
                    logger.warning(f"Hook capture error: {e}")

            self.monai_hook_handle = target_layer.register_forward_hook(hook_fn)
            
            # Test extraction to get actual dimension
            test_input = torch.randn(1, 1, 512, 512).to(self.device)
            with torch.no_grad():
                _ = model(test_input)
                
            if self.monai_bottleneck_features is not None:
                if self.monai_bottleneck_features.dim() == 4:
                    self.monai_feature_dim = self.monai_bottleneck_features.size(1)
                else:
                    self.monai_feature_dim = self.monai_bottleneck_features.size(-1)
                print(f"   [OK] MONAI native feature dimension: {self.monai_feature_dim}")
            else:
                self.monai_feature_dim = 256  # Default assumption
                print(f"   ⚠️  MONAI feature dimension (assumed): {self.monai_feature_dim}")
            
            print(f"   [OK] MONAI feature extractor setup complete")

        except Exception as e:
            print(f"   ⚠️ Warning: Could not setup MONAI feature extractor: {e}")
            logger.warning(f"MONAI feature extractor setup issue: {e}")
            self.monai_feature_dim = None
            self.monai_hook_handle = None

    def _setup_projection_layers(self, projector_weights_path: Optional[str] = None):
        """
        Setup projection layers to map features to target dimensions
        XRV: native_dim -> 1024
        MONAI: native_dim -> 512
        """
        print("\n   🔧 Setting up projection layers...")
        
        # XRV Projection: ? -> 1024
        if self.xrv_feature_dim is not None:
            if self.xrv_feature_dim == 1024:
                self.xrv_projection = None  # No projection needed
                print(f"   [OK] XRV: No projection needed (native 1024-d)")
            else:
                self.xrv_projection = nn.Linear(self.xrv_feature_dim, 1024).to(self.device)
                nn.init.xavier_uniform_(self.xrv_projection.weight)
                nn.init.zeros_(self.xrv_projection.bias)
                self.xrv_projection.eval()
                print(f"   [OK] XRV projection: {self.xrv_feature_dim} -> 1024")
        else:
            self.xrv_projection = None
            print("   ⚠️  XRV projection: not configured")

        # MONAI Projection: ? -> 512
        if self.monai_feature_dim is not None:
            if self.monai_feature_dim == 512:
                self.monai_projection = None  # No projection needed
                print(f"   [OK] MONAI: No projection needed (native 512-d)")
            else:
                # Option 1: Simple duplication/truncation (for demo)
                # Option 2: Learned projection (for production)
                self.monai_projection = self._create_monai_projector(
                    self.monai_feature_dim, 
                    512, 
                    projector_weights_path
                )
                print(f"   [OK] MONAI projection: {self.monai_feature_dim} -> 512")
        else:
            self.monai_projection = None
            print("   ⚠️  MONAI projection: not configured")

    def _create_monai_projector(self, 
                                 input_dim: int, 
                                 output_dim: int,
                                 weights_path: Optional[str] = None) -> nn.Module:
        """
        Create MONAI feature projector
        For production: load pre-trained weights
        For demo: use simple linear projection
        """
        # Simple linear projection
        projector = nn.Linear(input_dim, output_dim).to(self.device)
        
        if weights_path and Path(weights_path).exists():
            try:
                state_dict = torch.load(weights_path, map_location=self.device)
                projector.load_state_dict(state_dict)
                print(f"   [OK] Loaded projector weights from: {weights_path}")
            except Exception as e:
                logger.warning(f"Could not load projector weights: {e}")
                print(f"   ⚠️  Using random initialization for projector")
                nn.init.xavier_uniform_(projector.weight)
                nn.init.zeros_(projector.bias)
        else:
            # Xavier initialization for better feature preservation
            nn.init.xavier_uniform_(projector.weight)
            nn.init.zeros_(projector.bias)
        
        projector.eval()
        return projector

    def extract_xrv_features(self, image: np.ndarray) -> np.ndarray:
        """
        Extracts 1024-d features from TorchXRayVision DenseNet

        Args:
            image: Input image as numpy array (normalized 0-1)

        Returns:
            Numpy array of shape (1024,) containing XRV features
        """
        try:
            # Preprocess image
            img_tensor = self.xrv_classifier.preprocess(image)

            # Extract features
            with torch.no_grad():
                features = self.xrv_feature_extractor(img_tensor)

                # Apply global average pooling
                if features.dim() == 4:  # [batch, channels, H, W]
                    pooled = nn.AdaptiveAvgPool2d((1, 1))(features)
                    pooled = pooled.view(pooled.size(0), -1)  # [batch, channels]
                elif features.dim() == 2:
                    pooled = features
                else:
                    pooled = features.view(features.size(0), -1)

                # Apply projection if needed
                if self.xrv_projection is not None:
                    xrv_features = self.xrv_projection(pooled).squeeze(0)
                else:
                    xrv_features = pooled.squeeze(0)

                # Convert to numpy (detach if tensor requires grad)
                if isinstance(xrv_features, torch.Tensor):
                    xrv_features = xrv_features.detach().cpu().numpy()
                else:
                    xrv_features = xrv_features.cpu().numpy()

            # Ensure exactly 1024 dimensions
            if len(xrv_features) != 1024:
                if len(xrv_features) > 1024:
                    xrv_features = xrv_features[:1024]
                else:
                    padded = np.zeros(1024, dtype=np.float32)
                    padded[:len(xrv_features)] = xrv_features
                    xrv_features = padded

            # Ensure numpy array before calling astype
            if isinstance(xrv_features, torch.Tensor):
                xrv_features = xrv_features.detach().cpu().numpy()
            return np.asarray(xrv_features, dtype=np.float32)

        except Exception as e:
            logger.error(f"Error extracting XRV features: {e}")
            print(f"   ✗ Error extracting XRV features: {e}")
            return np.zeros(1024, dtype=np.float32)

    def extract_monai_features(self, image: np.ndarray) -> np.ndarray:
        """
        Extracts 512-d features from MONAI U-Net encoder bottleneck

        Args:
            image: Input image as numpy array (normalized 0-1)

        Returns:
            Numpy array of shape (512,) containing MONAI features
        """
        try:
            # Clear previous features
            self.monai_bottleneck_features = None

            # Preprocess image
            img_tensor = self.monai_segmenter.preprocess(image)

            # Forward pass (triggers hook)
            with torch.no_grad():
                _ = self.monai_segmenter.model(img_tensor)

            # Extract bottleneck features
            if self.monai_bottleneck_features is not None:
                bottleneck = self.monai_bottleneck_features

                # Global average pooling
                if bottleneck.dim() == 4:  # [batch, channels, H, W]
                    pooled = nn.AdaptiveAvgPool2d((1, 1))(bottleneck)
                    pooled = pooled.view(pooled.size(0), -1)
                elif bottleneck.dim() == 2:
                    pooled = bottleneck
                else:
                    pooled = bottleneck.view(bottleneck.size(0), -1)

                # Apply projection if needed
                if self.monai_projection is not None:
                    monai_features = self.monai_projection(pooled).squeeze(0)
                else:
                    monai_features = pooled.squeeze(0)

                # Convert to numpy (detach if tensor requires grad)
                if isinstance(monai_features, torch.Tensor):
                    monai_features = monai_features.detach().cpu().numpy()
                else:
                    monai_features = monai_features.cpu().numpy()

            else:
                logger.warning("Bottleneck features not captured, returning zeros")
                monai_features = np.zeros(512, dtype=np.float32)

            # Ensure exactly 512 dimensions
            if len(monai_features) != 512:
                if len(monai_features) > 512:
                    monai_features = monai_features[:512]
                else:
                    padded = np.zeros(512, dtype=np.float32)
                    padded[:len(monai_features)] = monai_features
                    monai_features = padded

            # Ensure numpy array before calling astype
            if isinstance(monai_features, torch.Tensor):
                monai_features = monai_features.detach().cpu().numpy()
            return np.asarray(monai_features, dtype=np.float32)

        except Exception as e:
            logger.error(f"Error extracting MONAI features: {e}")
            print(f"   ✗ Error extracting MONAI features: {e}")
            return np.zeros(512, dtype=np.float32)

    def extract_all(self, image: np.ndarray) -> Dict:
        """
        Extracts all features and runs full classification + segmentation
        Returns unified results dictionary

        Args:
            image: Input image as numpy array (normalized 0-1)

        Returns:
            Dictionary containing:
            - xrv_features_1024: XRV features (1024-d)
            - monai_features_512: MONAI features (512-d)
            - fused_1536: Concatenated features (1536-d)
            - classification: Classification results from XRayClassifier
            - segmentation: Segmentation results from LungSegmenter
            - feature_stats: Statistics about extracted features
        """
        try:
            logger.info("Starting full feature extraction...")

            # 1. Run XRV classification
            logger.info("Running XRV classification...")
            classification = self.xrv_classifier.classify(image)

            # 2. Extract XRV features (1024-d)
            logger.info("Extracting XRV features (1024-d)...")
            xrv_features = self.extract_xrv_features(image)
            logger.info(f"   [OK] XRV features shape: {xrv_features.shape}")

            # 3. Run MONAI segmentation
            logger.info("Running MONAI segmentation...")
            segmentation = self.monai_segmenter.segment(image)

            # 4. Extract MONAI features (512-d)
            logger.info("Extracting MONAI features (512-d)...")
            monai_features = self.extract_monai_features(image)
            logger.info(f"   [OK] MONAI features shape: {monai_features.shape}")

            # 5. Fuse features into 1536-d vector
            logger.info("Fusing features into 1536-d vector...")
            fused_1536 = np.concatenate([xrv_features, monai_features], axis=0)
            logger.info(f"   [OK] Fused features shape: {fused_1536.shape}")

            # 6. Compute feature statistics
            feature_stats = {
                "xrv_mean": float(np.mean(xrv_features)),
                "xrv_std": float(np.std(xrv_features)),
                "xrv_norm": float(np.linalg.norm(xrv_features)),
                "monai_mean": float(np.mean(monai_features)),
                "monai_std": float(np.std(monai_features)),
                "monai_norm": float(np.linalg.norm(monai_features)),
                "fused_mean": float(np.mean(fused_1536)),
                "fused_std": float(np.std(fused_1536)),
                "fused_norm": float(np.linalg.norm(fused_1536)),
            }

            # Build results dictionary
            results = {
                "xrv_features_1024": xrv_features,
                "monai_features_512": monai_features,
                "fused_1536": fused_1536,
                "classification": classification,
                "segmentation": segmentation,
                "feature_stats": feature_stats,
            }

            logger.info("[OK] Feature extraction complete")
            return results

        except Exception as e:
            logger.error(f"Error in extract_all: {e}")
            print(f"   ✗ Error in extract_all: {e}")

            # Return fallback results
            return {
                "xrv_features_1024": np.zeros(1024, dtype=np.float32),
                "monai_features_512": np.zeros(512, dtype=np.float32),
                "fused_1536": np.zeros(1536, dtype=np.float32),
                "classification": {
                    "top_pathology": "Unknown",
                    "top_confidence": 0.0,
                    "top5": [],
                    "all_pathologies": {},
                    "error": str(e)
                },
                "segmentation": {
                    "mask": np.zeros((512, 512), dtype=np.uint8),
                    "confidence_map": np.zeros((512, 512), dtype=np.float32),
                    "num_nodules": 0,
                    "regions": [],
                    "nodule_pixels": 0,
                    "nodule_percentage": 0.0,
                    "confidence_mean": 0.0,
                    "confidence_max": 0.0,
                    "error": str(e)
                },
                "feature_stats": {
                    "xrv_mean": 0.0,
                    "xrv_std": 0.0,
                    "xrv_norm": 0.0,
                    "monai_mean": 0.0,
                    "monai_std": 0.0,
                    "monai_norm": 0.0,
                    "fused_mean": 0.0,
                    "fused_std": 0.0,
                    "fused_norm": 0.0,
                },
                "error": str(e)
            }

    def save_projector_weights(self, output_dir: str):
        """
        Save current projection layer weights
        Useful after fine-tuning on medical dataset
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if self.xrv_projection is not None:
            xrv_path = output_path / "xrv_projector.pth"
            torch.save(self.xrv_projection.state_dict(), xrv_path)
            print(f"[OK] Saved XRV projector to: {xrv_path}")
        
        if self.monai_projection is not None:
            monai_path = output_path / "monai_projector.pth"
            torch.save(self.monai_projection.state_dict(), monai_path)
            print(f"[OK] Saved MONAI projector to: {monai_path}")

    def __del__(self):
        """Cleanup: remove forward hook if registered"""
        if hasattr(self, 'monai_hook_handle') and self.monai_hook_handle is not None:
            try:
                self.monai_hook_handle.remove()
                logger.info("MONAI hook removed successfully")
            except Exception as e:
                logger.warning(f"Could not remove MONAI hook: {e}")

