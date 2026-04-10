"""
Modèles Django pour l'application core
"""

from django.db import models
from django.contrib.auth.models import User


class Patient(models.Model):
    """
    Modèle pour stocker les informations des patients
    """
    patient_id = models.CharField(max_length=100, unique=True, verbose_name="ID Patient")
    first_name = models.CharField(max_length=100, blank=True, verbose_name="Prénom")
    last_name = models.CharField(max_length=100, blank=True, verbose_name="Nom")
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date de naissance")
    gender = models.CharField(max_length=10, choices=[
        ('M', 'Masculin'),
        ('F', 'Féminin'),
        ('O', 'Autre'),
    ], blank=True, verbose_name="Genre")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Date de mise à jour")

    class Meta:
        verbose_name = "Patient"
        verbose_name_plural = "Patients"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.patient_id} - {self.first_name} {self.last_name}"


class MedicalStudy(models.Model):
    """
    Modèle pour stocker les études médicales (radiographies, etc.)
    """
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='studies', verbose_name="Patient")
    study_id = models.CharField(max_length=100, unique=True, verbose_name="ID Étude")
    study_date = models.DateField(null=True, blank=True, verbose_name="Date de l'étude")
    modality = models.CharField(max_length=50, blank=True, verbose_name="Modalité")
    description = models.TextField(blank=True, verbose_name="Description")
    dicom_file_path = models.CharField(max_length=500, blank=True, verbose_name="Chemin fichier DICOM")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Date de mise à jour")

    class Meta:
        verbose_name = "Étude médicale"
        verbose_name_plural = "Études médicales"
        ordering = ['-study_date', '-created_at']

    def __str__(self):
        return f"{self.study_id} - {self.patient.patient_id} - {self.study_date}"


class AnalysisResult(models.Model):
    """
    Modèle pour stocker les résultats d'analyse du système de vision hybride
    """
    study = models.OneToOneField(MedicalStudy, on_delete=models.CASCADE, related_name='analysis_result', verbose_name="Étude")
    
    # Résultats de classification
    top_pathology = models.CharField(max_length=200, blank=True, default='', verbose_name="Pathologie principale")
    top_confidence = models.FloatField(default=0.0, verbose_name="Confiance")
    classification_data = models.JSONField(default=dict, blank=True, verbose_name="Données de classification")
    
    # Résultats de segmentation
    num_nodules = models.IntegerField(default=0, verbose_name="Nombre de nodules")
    nodule_percentage = models.FloatField(default=0.0, verbose_name="Pourcentage de nodules")
    segmentation_data = models.JSONField(default=dict, blank=True, verbose_name="Données de segmentation")
    
    # Score de risque
    risk_score = models.IntegerField(default=0, verbose_name="Score de risque")
    risk_factors = models.JSONField(default=list, blank=True, verbose_name="Facteurs de risque")
    interpretation = models.TextField(blank=True, default='', verbose_name="Interprétation")
    urgency = models.CharField(max_length=50, blank=True, default='UNKNOWN', verbose_name="Niveau d'urgence")
    
    # Rapport médical généré par LLM
    medical_report = models.TextField(blank=True, default='', verbose_name="Rapport médical")
    recommendations = models.JSONField(default=list, blank=True, verbose_name="Recommandations")
    
    # Contexte RAG
    rag_context = models.JSONField(default=dict, blank=True, verbose_name="Contexte RAG")
    
    # Visualisation
    visualization_path = models.CharField(max_length=500, blank=True, default='', verbose_name="Chemin visualisation")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Date de mise à jour")

    class Meta:
        verbose_name = "Résultat d'analyse"
        verbose_name_plural = "Résultats d'analyse"
        ordering = ['-created_at']

    def __str__(self):
        return f"Analyse {self.study.study_id} - {self.top_pathology} ({self.risk_score}/7)"
















