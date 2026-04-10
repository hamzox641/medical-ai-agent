"""
Classification de radiographies pulmonaires avec TorchXRayVision (DenseNet121)
"""

import torch
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class XRayClassifier:
    """
    Classifieur de radiographies pulmonaires utilisant TorchXRayVision
    Modèle: DenseNet121 pré-entraîné
    """

    def __init__(self, model_name: str = "densenet121-res224-all"):
        """
        Initialise le classifieur XRV
        
        Args:
            model_name: Nom du modèle à charger (par défaut: densenet121-res224-all)
        """
        # Lazy import pour éviter les erreurs de compatibilité au démarrage Django
        import torchxrayvision as xrv
        
        print(f"\n🔍 Initialisation XRayClassifier: {model_name}")
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"   -> Device: {self.device}")
        
        try:
            # Charger le modèle pré-entraîné
            self.model = xrv.models.DenseNet(weights=model_name)
            self.model = self.model.to(self.device)
            self.model.eval()
            
            # Obtenir les noms des pathologies
            self.pathology_names = xrv.datasets.default_pathologies
            
            print(f"   [OK] Modèle chargé: {len(self.pathology_names)} pathologies")
        except Exception as e:
            print(f"   ✗ Erreur lors du chargement du modèle: {e}")
            raise

    def preprocess(self, image: np.ndarray) -> torch.Tensor:
        """
        Prétraite l'image pour le modèle XRV
        
        Args:
            image: Image numpy normalisée (0-1)
            
        Returns:
            Tensor PyTorch prêt pour le modèle
        """
        # Redimensionner à 224x224 (taille attendue par DenseNet121)
        try:
            from skimage.transform import resize
        except ImportError:
            import cv2
            resize = lambda img, size: cv2.resize(img, size[::-1], interpolation=cv2.INTER_AREA)
        
        if image.ndim == 3:
            image = image[:, :, 0]  # Prendre le premier canal si RGB
        
        # Redimensionner
        img_resized = resize(image, (224, 224), anti_aliasing=True)
        
        # Convertir en tensor et normaliser
        img_tensor = torch.from_numpy(img_resized).float()
        img_tensor = img_tensor.unsqueeze(0).unsqueeze(0)  # [1, 1, 224, 224]
        
        # Normalisation XRV (window/level)
        # Lazy import pour éviter les erreurs de compatibilité au démarrage Django
        import torchxrayvision as xrv
        try:
            # XRV normalize expects tensor on CPU and may call .astype() internally
            # Convert to numpy, normalize, then convert back to tensor
            img_np = img_tensor.cpu().detach().numpy()
            img_np = xrv.datasets.normalize(img_np, maxval=1.0)
            img_tensor = torch.from_numpy(img_np).float()
        except Exception as e:
            # Fallback: simple normalization if XRV normalize fails
            logger.warning(f"XRV normalize failed, using fallback: {e}")
            img_tensor = (img_tensor - img_tensor.min()) / (img_tensor.max() - img_tensor.min() + 1e-8)
        
        return img_tensor.to(self.device)

    def classify(self, image: np.ndarray) -> Dict:
        """
        Classifie une image de radiographie
        
        Args:
            image: Image numpy normalisée (0-1)
            
        Returns:
            Dictionnaire avec les résultats de classification
        """
        try:
            # Prétraitement
            img_tensor = self.preprocess(image)
            
            # Inférence
            with torch.no_grad():
                output = self.model(img_tensor)
                probs = torch.sigmoid(output).detach().cpu().numpy()[0]
            
            # Obtenir les top 5 pathologies
            top5_indices = np.argsort(probs)[::-1][:5]
            top5 = [
                (self.pathology_names[i], float(probs[i]))
                for i in top5_indices
            ]
            
            # Pathologie principale
            top_idx = top5_indices[0]
            top_pathology = self.pathology_names[top_idx]
            top_confidence = float(probs[top_idx])
            
            return {
                "top_pathology": top_pathology,
                "top_confidence": top_confidence,
                "top5": top5,
                "all_pathologies": {
                    self.pathology_names[i]: float(probs[i])
                    for i in range(len(self.pathology_names))
                }
            }
            
        except Exception as e:
            print(f"   ✗ Erreur lors de la classification: {e}")
            return {
                "top_pathology": "Unknown",
                "top_confidence": 0.0,
                "top5": [],
                "all_pathologies": {},
                "error": str(e)
            }

