"""
Configuration de l'admin Django pour l'application core
"""

from django.contrib import admin
from apps.core.models import Patient, MedicalStudy, AnalysisResult


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'first_name', 'last_name', 'gender', 'date_of_birth', 'created_at')
    list_filter = ('gender', 'created_at')
    search_fields = ('patient_id', 'first_name', 'last_name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(MedicalStudy)
class MedicalStudyAdmin(admin.ModelAdmin):
    list_display = ('study_id', 'patient', 'study_date', 'modality', 'created_at')
    list_filter = ('modality', 'study_date', 'created_at')
    search_fields = ('study_id', 'patient__patient_id', 'patient__first_name', 'patient__last_name')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('patient',)


@admin.register(AnalysisResult)
class AnalysisResultAdmin(admin.ModelAdmin):
    list_display = ('study', 'top_pathology', 'top_confidence', 'num_nodules', 'risk_score', 'created_at')
    list_filter = ('risk_score', 'top_pathology', 'created_at')
    search_fields = ('study__study_id', 'top_pathology', 'interpretation')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('study',)
















