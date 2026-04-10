# Système de Vision Hybride - Guide d'utilisation

## Vue d'ensemble

Le système de vision hybride combine deux approches d'IA pour l'analyse de radiographies pulmonaires :

1. **Classification** : Utilise TorchXRayVision (DenseNet121) pour identifier les pathologies
2. **Segmentation** : Utilise MONAI U-Net 2D pour détecter les nodules et zones suspectes

## Structure des fichiers

```
apps/ai_engine/
├── models/
│   ├── xrv_classifier.py      # Classifieur XRV
│   └── monai_segmenter.py      # Segmentateur MONAI
├── services/
│   └── vision_analyzer.py      # Système hybride principal
└── utils/
    ├── constants.py            # Constantes
    └── image_utils.py          # Utilitaires d'images
```

## Utilisation basique

### 1. Utilisation directe en Python

```python
from apps.ai_engine.services.vision_analyzer import HybridVisionSystem

# Initialiser le système
system = HybridVisionSystem()

# Analyser un fichier DICOM ou NPY
results = system.analyze_dicom("chemin/vers/fichier.dcm")

# Accéder aux résultats
print(f"Pathologie: {results['classification']['top_pathology']}")
print(f"Confiance: {results['classification']['top_confidence']}")
print(f"Nodules: {results['segmentation']['num_nodules']}")
print(f"Score de risque: {results['risk_score']}/7")
print(f"Visualisation: {results['visualization_path']}")
```

### 2. Utilisation via l'API REST

#### Endpoint: `POST /api/v1/analyze/dicom/`

**Requête:**
```json
{
    "file_path": "sample_images/patient001.dcm"
}
```

**Réponse:**
```json
{
    "success": true,
    "results": {
        "metadata": {...},
        "classification": {
            "top_pathology": "Pneumonia",
            "top_confidence": 0.85,
            "top5": [...]
        },
        "segmentation": {
            "num_nodules": 2,
            "nodule_percentage": 1.5,
            ...
        },
        "risk_score": 5,
        "risk_factors": [...],
        "interpretation": "RISQUE ÉLEVÉ - Consultation urgente recommandée",
        "color": "🔴"
    },
    "visualization_url": "/media/results/patient001_hybrid_analysis.png"
}
```

### 3. Script de test

```bash
# Depuis le répertoire du projet
python manage.py shell < medical_agent_backend/scripts/test_hybrid_vision.py
```

## Format des résultats

### Classification
- `top_pathology`: Pathologie principale détectée
- `top_confidence`: Niveau de confiance (0-1)
- `top5`: Top 5 des pathologies avec leurs probabilités
- `all_pathologies`: Toutes les pathologies avec leurs scores

### Segmentation
- `num_nodules`: Nombre de nodules détectés
- `nodule_percentage`: Pourcentage de pixels affectés
- `nodule_pixels`: Nombre total de pixels dans les nodules
- `regions`: Liste des régions détectées avec leurs coordonnées
- `confidence_map`: Carte de confiance de la segmentation
- `mask`: Masque binaire des zones détectées

### Score de risque
- **0-2**: Risque faible (🟢)
- **3-4**: Risque modéré (🟡)
- **5-7**: Risque élevé (🔴)

## Formats supportés

- **DICOM** (`.dcm`, `.dicom`)
- **NumPy** (`.npy`)

## Visualisations

Le système génère automatiquement une visualisation complète sauvegardée dans :
- `media/results/{nom_fichier}_hybrid_analysis.png`

La visualisation inclut :
1. Image originale
2. Top 5 pathologies (graphique en barres)
3. Carte de confiance
4. Masque de segmentation
5. Overlay avec détections
6. Statistiques de segmentation
7. Rapport complet d'analyse

## Notes importantes

⚠️ **Ce système est une démonstration** basée sur des modèles pré-entraînés généraux.

Pour un usage clinique réel :
- Fine-tuning sur un dataset médical spécifique
- Validation par des radiologues experts
- Certification médicale appropriée
- Tests de robustesse et de sécurité

## Dépendances

Toutes les dépendances sont déjà dans `requirements.txt` :
- `torchxrayvision==1.2.1`
- `monai==1.3.0`
- `pydicom==2.4.3`
- `opencv-python==4.8.1.78`
- `matplotlib==3.8.2`
- `scikit-image==0.22.0`

