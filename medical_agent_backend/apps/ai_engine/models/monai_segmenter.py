"""
Segmentation pulmonaire avec MONAI U-Net 2D
Détection de nodules et zones suspectes
"""

import torch
import numpy as np
from typing import Dict, List
import cv2
from skimage import measure, morphology
from monai.networks.nets import UNet
from monai.networks.layers import Norm


class LungSegmenter:
    """
    Segmentateur de poumons utilisant MONAI U-Net 2D
    Détecte les nodules et zones suspectes
    """

    def __init__(self, input_size: int = 512):
        """
        Initialise le segmentateur MONAI
        
        Args:
            input_size: Taille d'entrée du modèle (512x512 par défaut)
        """
        print(f"\n🎯 Initialisation LungSegmenter: {input_size}x{input_size}")
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.input_size = input_size
        print(f"   -> Device: {self.device}")
        
        try:
            # Créer un U-Net 2D (démo - modèle non entraîné, smart init)
            self.model = UNet(
                spatial_dims=2,
                in_channels=1,
                out_channels=1,
                channels=(16, 32, 64, 128, 256),
                strides=(2, 2, 2, 2),
                num_res_units=2,
                norm=Norm.BATCH,
            )
            
            # Initialisation intelligente des poids
            self._smart_init()
            
            self.model = self.model.to(self.device)
            self.model.eval()
            
            print(f"   [OK] Modèle U-Net 2D initialisé (démo)")
        except Exception as e:
            print(f"   ✗ Erreur lors de l'initialisation: {e}")
            raise

    def _smart_init(self):
        """
        Initialisation intelligente des poids du modèle
        (Pour démo - en production, charger un modèle pré-entraîné)
        """
        for m in self.model.modules():
            if isinstance(m, torch.nn.Conv2d):
                torch.nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
                if m.bias is not None:
                    torch.nn.init.constant_(m.bias, 0)
            elif isinstance(m, torch.nn.BatchNorm2d):
                torch.nn.init.constant_(m.weight, 1)
                torch.nn.init.constant_(m.bias, 0)

    def preprocess(self, image: np.ndarray) -> torch.Tensor:
        """
        Prétraite l'image pour la segmentation
        
        Args:
            image: Image numpy normalisée (0-1)
            
        Returns:
            Tensor PyTorch prêt pour le modèle
        """
        # Redimensionner à la taille d'entrée
        img_resized = cv2.resize(image, (self.input_size, self.input_size))
        
        # Convertir en tensor
        img_tensor = torch.from_numpy(img_resized).float()
        img_tensor = img_tensor.unsqueeze(0).unsqueeze(0)  # [1, 1, 512, 512]
        
        # Normalisation
        img_tensor = (img_tensor - img_tensor.mean()) / (img_tensor.std() + 1e-8)
        
        return img_tensor.to(self.device)

    def postprocess(self, output: torch.Tensor, original_shape: tuple) -> Dict:
        """
        Post-traite la sortie du modèle pour extraire les régions
        
        Args:
            output: Sortie du modèle (masque de probabilité)
            original_shape: Shape de l'image originale
            
        Returns:
            Dictionnaire avec masque, régions détectées, etc.
        """
        # Convertir en numpy (detach si nécessaire)
        mask_prob = torch.sigmoid(output).detach().cpu().numpy()[0, 0]
        
        # Seuillage pour obtenir le masque binaire
        threshold = 0.5
        mask_binary = (mask_prob > threshold).astype(np.uint8)
        
        # Redimensionner au format original
        mask_resized = cv2.resize(mask_binary, original_shape[::-1], interpolation=cv2.INTER_NEAREST)
        prob_resized = cv2.resize(mask_prob, original_shape[::-1], interpolation=cv2.INTER_LINEAR)
        
        # Détecter les régions connectées (nodules)
        labeled_mask = measure.label(mask_resized)
        regions = measure.regionprops(labeled_mask)
        
        # Filtrer les petites régions (bruit)
        min_area = 50  # pixels minimum
        nodule_regions = []
        
        for i, region in enumerate(regions):
            if region.area >= min_area:
                bbox = region.bbox  # (min_row, min_col, max_row, max_col)
                centroid = region.centroid  # (row, col)
                
                nodule_regions.append({
                    "id": i + 1,
                    "area": region.area,
                    "bbox": (bbox[1], bbox[0], bbox[3] - bbox[1], bbox[2] - bbox[0]),  # (x, y, w, h)
                    "centroid": (int(centroid[1]), int(centroid[0])),  # (x, y)
                })
        
        # Statistiques
        num_nodules = len(nodule_regions)
        nodule_pixels = int(mask_resized.sum())
        total_pixels = mask_resized.size
        nodule_percentage = (nodule_pixels / total_pixels) * 100
        
        confidence_mean = float(prob_resized[mask_resized > 0].mean() if mask_resized.sum() > 0 else 0.0)
        confidence_max = float(prob_resized.max())
        
        return {
            "mask": mask_resized,
            "confidence_map": prob_resized,
            "num_nodules": num_nodules,
            "regions": nodule_regions,
            "nodule_pixels": nodule_pixels,
            "nodule_percentage": nodule_percentage,
            "confidence_mean": confidence_mean,
            "confidence_max": confidence_max,
        }

    def segment(self, image: np.ndarray) -> Dict:
        """
        Segmente une image pour détecter les nodules
        
        Args:
            image: Image numpy normalisée (0-1)
            
        Returns:
            Dictionnaire avec les résultats de segmentation
        """
        try:
            original_shape = image.shape
            
            # Prétraitement
            img_tensor = self.preprocess(image)
            
            # Inférence
            with torch.no_grad():
                output = self.model(img_tensor)
            
            # Post-traitement
            results = self.postprocess(output, original_shape)
            
            return results
            
        except Exception as e:
            print(f"   ✗ Erreur lors de la segmentation: {e}")
            return {
                "mask": np.zeros_like(image, dtype=np.uint8),
                "confidence_map": np.zeros_like(image),
                "num_nodules": 0,
                "regions": [],
                "nodule_pixels": 0,
                "nodule_percentage": 0.0,
                "confidence_mean": 0.0,
                "confidence_max": 0.0,
                "error": str(e)
            }

