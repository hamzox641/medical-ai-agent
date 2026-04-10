"""
Script de test pour le système de vision hybride
Utilisation: python manage.py shell < test_hybrid_vision.py
ou: python manage.py runscript test_hybrid_vision
"""

import os
import sys
import django
import numpy as np
import cv2
from pathlib import Path

# Configuration Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.ai_engine.services.vision_analyzer import HybridVisionSystem


def create_synthetic_image(output_path: str):
    """
    Crée une image synthétique pour les tests
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Créer une image de test avec des "nodules" simulés
    img = np.random.rand(512, 512) * 0.3
    
    # Ajouter quelques cercles pour simuler des nodules
    cv2.circle(img, (256, 256), 40, 0.9, -1)
    cv2.circle(img, (150, 350), 25, 0.8, -1)
    cv2.circle(img, (400, 150), 30, 0.85, -1)
    
    # Sauvegarder en .npy
    np.save(output_path, img.astype(np.float32))
    print(f"✅ Image synthétique créée: {output_path}")
    return output_path


def main():
    """
    Fonction principale de test
    """
    print("""
╔══════════════════════════════════════════════════════════════╗
║          HYBRID VISION SYSTEM - LUNG AGENT (PARTIE VISION)   ║
║                                                              ║
║  🔍 Classification: TorchXRayVision (DenseNet121)            ║
║  🎯 Segmentation : MONAI U-Net 2D (démo, smart init)         ║
╚══════════════════════════════════════════════════════════════╝
""")

    # Initialiser le système
    system = HybridVisionSystem()

    # Chercher des fichiers DICOM existants
    base_dir = Path(__file__).parent.parent
    sample_dir = base_dir / "sample_images"
    dicom_files = [
        sample_dir / "patient001.dcm",
        sample_dir / "patient002.dcm",
        sample_dir / "patient003.dcm",
    ]

    existing = [f for f in dicom_files if f.exists()]

    if not existing:
        print("\n⚠️ Aucun DICOM trouvé dans sample_images/.")
        print("   → Création d'une image synthétique pour la démo.\n")

        # Créer une image synthétique
        npy_path = str(sample_dir / "synthetic_test.npy")
        create_synthetic_image(npy_path)

        # Analyser l'image synthétique
        combined = system.analyze_dicom(npy_path)
        if combined:
            system.print_summary(combined)
    else:
        # Analyser les fichiers DICOM existants
        for f in existing:
            combined = system.analyze_dicom(str(f))
            if combined:
                system.print_summary(combined)
                print(f"\n📁 Visualisation disponible: {combined.get('visualization_path', 'N/A')}")


if __name__ == "__main__":
    main()

