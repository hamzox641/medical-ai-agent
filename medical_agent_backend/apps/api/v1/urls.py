"""
URLs pour l'API v1
"""

from django.urls import path
from medical_agent_backend.apps.api.v1 import views

app_name = 'api_v1'

urlpatterns = [
    path('analyze/dicom/', views.analyze_dicom, name='analyze_dicom'),
    path('chat/', views.chat, name='chat'),
    path('reports/', views.reports_list, name='reports_list'),
    path('reports/<str:report_id>/', views.report_detail, name='report_detail'),
    path('health/', views.health_check, name='health_check'),
]
