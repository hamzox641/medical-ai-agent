"""
Constantes pour le système de vision médicale
"""

# Tailles d'images
DEFAULT_IMAGE_SIZE = 512
XRV_INPUT_SIZE = 224
MONAI_INPUT_SIZE = 512

# Seuils de confiance
HIGH_CONFIDENCE_THRESHOLD = 0.7
MEDIUM_CONFIDENCE_THRESHOLD = 0.5
LOW_CONFIDENCE_THRESHOLD = 0.3

# Seuils de segmentation
SEGMENTATION_THRESHOLD = 0.5
MIN_NODULE_AREA = 50  # pixels minimum pour considérer une région comme nodule

# Scores de risque
RISK_SCORE_HIGH = 5
RISK_SCORE_MEDIUM = 3

# Formats supportés
SUPPORTED_IMAGE_FORMATS = ['.dcm', '.npy', '.png', '.jpg', '.jpeg']
SUPPORTED_DICOM_FORMATS = ['.dcm', '.dicom']

