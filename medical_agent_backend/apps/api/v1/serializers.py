"""
Serializers pour l'API de vision médicale
"""

from rest_framework import serializers


class DICOMAnalysisRequestSerializer(serializers.Serializer):
    """Serializer pour les requêtes d'analyse DICOM"""
    file_path = serializers.CharField(
        help_text="Chemin vers le fichier DICOM ou NPY à analyser"
    )


class ClassificationResultSerializer(serializers.Serializer):
    """Serializer pour les résultats de classification"""
    top_pathology = serializers.CharField()
    top_confidence = serializers.FloatField()
    top5 = serializers.ListField(
        child=serializers.ListField(
            child=serializers.CharField()
        )
    )


class SegmentationResultSerializer(serializers.Serializer):
    """Serializer pour les résultats de segmentation"""
    num_nodules = serializers.IntegerField()
    nodule_percentage = serializers.FloatField()
    nodule_pixels = serializers.IntegerField()
    confidence_mean = serializers.FloatField()
    confidence_max = serializers.FloatField()
    regions = serializers.ListField()


class HybridAnalysisResultSerializer(serializers.Serializer):
    """Serializer pour les résultats complets d'analyse hybride"""
    metadata = serializers.DictField()
    classification = ClassificationResultSerializer()
    segmentation = SegmentationResultSerializer()
    risk_score = serializers.IntegerField()
    risk_factors = serializers.ListField(child=serializers.CharField())
    interpretation = serializers.CharField()
    color = serializers.CharField()
    visualization_path = serializers.CharField(required=False)


class MedicalReportSerializer(serializers.Serializer):
    """Serializer pour les résultats complets avec rapport médical"""
    vision_analysis = serializers.DictField()
    rag_context = serializers.DictField()
    medical_report = serializers.CharField()
    recommendations = serializers.ListField(child=serializers.CharField())
    urgency = serializers.CharField()
    timestamp = serializers.CharField()
    visualization_path = serializers.CharField(required=False)


class ChatRequestSerializer(serializers.Serializer):
    """Serializer pour les requêtes de chat"""
    message = serializers.CharField(required=True)
    report_id = serializers.CharField(required=False, allow_blank=True)
    session_id = serializers.CharField(required=False, allow_blank=True)
    report_data = serializers.DictField(required=False)


class ChatResponseSerializer(serializers.Serializer):
    """Serializer pour les réponses de chat"""
    message = serializers.CharField()
    session_id = serializers.CharField()

