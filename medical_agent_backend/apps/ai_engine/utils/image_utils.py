"""
Utilitaires pour le traitement d'images médicales
"""

import numpy as np
import cv2
from typing import Tuple, Optional
from skimage.transform import resize


def normalize_image(image: np.ndarray, method: str = "minmax") -> np.ndarray:
    """
    Normalise une image médicale
    
    Args:
        image: Image numpy
        method: Méthode de normalisation ('minmax', 'zscore', 'histogram')
        
    Returns:
        Image normalisée
    """
    if method == "minmax":
        img_min = image.min()
        img_max = image.max()
        if img_max > img_min:
            return (image - img_min) / (img_max - img_min)
        return image
    
    elif method == "zscore":
        mean = image.mean()
        std = image.std()
        if std > 0:
            return (image - mean) / std
        return image
    
    elif method == "histogram":
        # Égalisation d'histogramme
        if image.dtype != np.uint8:
            image_uint8 = (image * 255).astype(np.uint8)
        else:
            image_uint8 = image
        return cv2.equalizeHist(image_uint8).astype(np.float32) / 255.0
    
    return image


def resize_image(image: np.ndarray, target_size: Tuple[int, int], 
                 preserve_aspect: bool = False) -> np.ndarray:
    """
    Redimensionne une image
    
    Args:
        image: Image numpy
        target_size: (width, height) ou (height, width)
        preserve_aspect: Si True, préserve le ratio d'aspect
        
    Returns:
        Image redimensionnée
    """
    if preserve_aspect:
        h, w = image.shape[:2]
        target_h, target_w = target_size
        
        # Calculer le ratio
        ratio = min(target_h / h, target_w / w)
        new_h, new_w = int(h * ratio), int(w * ratio)
        
        # Redimensionner
        resized = resize(image, (new_h, new_w), anti_aliasing=True)
        
        # Padding si nécessaire
        pad_h = (target_h - new_h) // 2
        pad_w = (target_w - new_w) // 2
        
        if len(image.shape) == 2:
            padded = np.zeros((target_h, target_w), dtype=resized.dtype)
            padded[pad_h:pad_h+new_h, pad_w:pad_w+new_w] = resized
        else:
            padded = np.zeros((target_h, target_w, image.shape[2]), dtype=resized.dtype)
            padded[pad_h:pad_h+new_h, pad_w:pad_w+new_w] = resized
        
        return padded
    else:
        return resize(image, target_size, anti_aliasing=True)


def enhance_contrast(image: np.ndarray, alpha: float = 1.5, beta: int = 0) -> np.ndarray:
    """
    Améliore le contraste d'une image
    
    Args:
        image: Image numpy normalisée (0-1)
        alpha: Facteur de contraste
        beta: Facteur de luminosité
        
    Returns:
        Image avec contraste amélioré
    """
    if image.dtype != np.uint8:
        image_uint8 = (image * 255).astype(np.uint8)
    else:
        image_uint8 = image
    
    enhanced = cv2.convertScaleAbs(image_uint8, alpha=alpha, beta=beta)
    return enhanced.astype(np.float32) / 255.0


def apply_window_level(image: np.ndarray, window: float = 1.0, 
                       level: float = 0.5) -> np.ndarray:
    """
    Applique une transformation window/level (typique en imagerie médicale)
    
    Args:
        image: Image numpy normalisée (0-1)
        window: Largeur de la fenêtre
        level: Niveau central
        
    Returns:
        Image transformée
    """
    img_min = level - window / 2
    img_max = level + window / 2
    
    clipped = np.clip(image, img_min, img_max)
    normalized = (clipped - img_min) / (img_max - img_min + 1e-8)
    
    return normalized

