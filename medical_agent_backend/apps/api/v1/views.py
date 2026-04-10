"""
Vues API pour l'analyse d'images médicales
"""

import os
import logging
import uuid
import json
from datetime import datetime
import numpy as np
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.conf import settings
from django.http import JsonResponse

from apps.ai_engine.services.vision_analyzer import HybridVisionSystem
from apps.llm_service.services.medical_agent import MedicalAgent
from apps.api.v1.serializers import (
    DICOMAnalysisRequestSerializer,
    HybridAnalysisResultSerializer,
    ChatRequestSerializer,
    ChatResponseSerializer,
    MedicalReportSerializer
)
from apps.llm_service.services.report_chatbot import ReportChatbot
from apps.llm_service.services.conversation_manager import ConversationManager
from apps.core.models import Patient, MedicalStudy, AnalysisResult

logger = logging.getLogger(__name__)

# Global conversation manager instance
conversation_manager = ConversationManager()


def convert_numpy_to_list(obj):
    """
    Recursively convert numpy arrays and numpy scalars to Python lists/values
    for JSON serialization
    """
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.integer, np.floating)):
        return obj.item()
    elif isinstance(obj, dict):
        return {key: convert_numpy_to_list(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [convert_numpy_to_list(item) for item in obj]
    else:
        return obj


def _determine_urgency_from_risk_score(risk, results):
    """
    Détermine l'urgency correctement basée sur le risk_score limité à 7.
    
    Args:
        risk: Objet risk avec risk_score et urgency potentiels
        results: Résultats de l'analyse avec urgency potentiel
        
    Returns:
        Urgency string: URGENT, MODERATE, ou NON-URGENT
    """
    # Récupérer le score limité (déjà limité à 7 par _assess_risk)
    risk_score = risk.get('risk_score', risk.get('score', 0))
    
    # S'assurer que le score ne dépasse pas 7 (safety check)
    risk_score = min(int(risk_score), 7)
    
    # Priorité 1: Utiliser l'urgency depuis l'objet risk (calculé par _assess_risk)
    urgency_from_risk = risk.get('urgency')
    if urgency_from_risk and urgency_from_risk in ['URGENT', 'MODERATE', 'NON-URGENT']:
        logger.info(f"[URGENCY] Using urgency from risk object: {urgency_from_risk} (score: {risk_score}/7)")
        return urgency_from_risk
    
    # Priorité 2: Utiliser l'urgency depuis results (calculé par _parse_report)
    urgency_from_results = results.get('urgency')
    if urgency_from_results and urgency_from_results in ['URGENT', 'MODERATE', 'NON-URGENT']:
        logger.info(f"[URGENCY] Using urgency from results: {urgency_from_results} (score: {risk_score}/7)")
        return urgency_from_results
    
    # Priorité 3: Calculer depuis le score limité
    # Score 0-2 → NON-URGENT
    # Score 3-4 → MODERATE
    # Score 5-7 → URGENT
    if risk_score >= 5:
        calculated_urgency = "URGENT"
    elif risk_score >= 3:
        calculated_urgency = "MODERATE"
    else:
        calculated_urgency = "NON-URGENT"
    
    logger.info(f"[URGENCY] Calculated urgency from score: {calculated_urgency} (score: {risk_score}/7)")
    return calculated_urgency


@api_view(['POST'])
@permission_classes([AllowAny])
def analyze_dicom(request):
    """
    Endpoint pour analyser un fichier DICOM ou NPY
    
    Accepts:
    - multipart/form-data with 'file' field (file upload)
    - JSON with 'file_path' field (path to existing file)
    
    Optional:
    - 'patient_context' field (JSON string with patient info)
    
    Returns:
        Résultats complets de l'analyse avec rapport médical
    """
    file_path = None
    patient_context = {}
    
    # Handle file upload (multipart/form-data)
    if 'file' in request.FILES:
        uploaded_file = request.FILES['file']
        
        # Save uploaded file to media directory
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads', 'dicom')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename
        file_ext = os.path.splitext(uploaded_file.name)[1] or '.dcm'
        unique_filename = f"{uuid.uuid4().hex}{file_ext}"
        file_path = os.path.join(upload_dir, unique_filename)
        
        # Save file
        with open(file_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
        
        logger.info(f"File uploaded: {uploaded_file.name} -> {file_path}")
        
        # Parse patient context if provided
        if 'patient_context' in request.POST:
            try:
                patient_context = json.loads(request.POST['patient_context'])
            except (json.JSONDecodeError, TypeError):
                logger.warning("Invalid patient_context JSON, using empty dict")
                patient_context = {}
    
    # Handle file path (JSON)
    elif request.content_type == 'application/json':
        serializer = DICOMAnalysisRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid request", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
    
        file_path = serializer.validated_data['file_path']
    
        # Check if file exists
        if not os.path.exists(file_path):
            # Try in MEDIA_ROOT/uploads/dicom/
            media_path = os.path.join(settings.MEDIA_ROOT, "uploads", "dicom", os.path.basename(file_path))
            if os.path.exists(media_path):
                file_path = media_path
            else:
                return Response(
                    {"error": f"File not found: {file_path}"},
                    status=status.HTTP_404_NOT_FOUND
                )
    else:
        return Response(
            {"error": "No file provided. Send 'file' in multipart/form-data or 'file_path' in JSON"},
            status=status.HTTP_400_BAD_REQUEST
            )
    
    try:
        # Determine LLM provider
        llm_provider = getattr(settings, 'LLM_PROVIDER', 'openai')
        if llm_provider == 'auto':
            if hasattr(settings, 'OPENAI_API_KEY') and getattr(settings, 'OPENAI_API_KEY', None):
                llm_provider = 'openai'
            elif hasattr(settings, 'ANTHROPIC_API_KEY') and getattr(settings, 'ANTHROPIC_API_KEY', None):
                llm_provider = 'claude'
            else:
                llm_provider = 'openai'
        
        logger.info(f"Starting analysis with {llm_provider} provider")
        
        # Use MedicalAgent for full pipeline (Vision + RAG + LLM)
        agent = MedicalAgent(llm_provider=llm_provider)
        results = agent.analyze_dicom(file_path)
        
        if 'error' in results:
            return Response(
                {"error": "Analysis failed", "details": results['error']},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Extract data for database storage
        vision_analysis = results.get('vision_analysis', {})
        classification = vision_analysis.get('classification', {})
        segmentation = vision_analysis.get('segmentation', {})
        metadata = vision_analysis.get('metadata', {})
        
        # Build risk object from vision_analysis (risk_score is at root level, not in 'risk' key)
        # vision_analyzer.analyze() returns: risk_score, risk_level, urgency, risk_factors, interpretation, color at root level
        risk_score_from_vision_raw = vision_analysis.get('risk_score', 0)
        risk_factors_from_vision = vision_analysis.get('risk_factors', [])
        risk_interpretation = vision_analysis.get('interpretation', '')
        risk_color = vision_analysis.get('color', 'green')
        
        # CRITICAL: Ensure score doesn't exceed 7 (force limit even if _assess_risk didn't)
        risk_score_from_vision = min(int(risk_score_from_vision_raw), 7)
        
        # Log if score was limited
        score_was_limited = int(risk_score_from_vision_raw) > 7
        if score_was_limited:
            logger.warning(f"[RISK] ⚠️ Score from vision_analysis exceeded 7! Raw: {risk_score_from_vision_raw}, Limited to: {risk_score_from_vision}")
        
        # Get risk level and urgency from vision_analysis (set by _assess_risk)
        risk_level_from_vision = vision_analysis.get('risk_level', None)
        urgency_from_vision = vision_analysis.get('urgency', None)
        
        # CRITICAL: If score was limited, we MUST recalculate urgency from the limited score
        # because the urgency from vision_analysis might be based on the raw (unlimited) score
        if score_was_limited:
            logger.warning(f"[RISK] Score was limited, recalculating urgency from limited score {risk_score_from_vision}")
            if risk_score_from_vision >= 5:
                risk_level_from_vision = 'HIGH'
                urgency_from_vision = 'URGENT'
            elif risk_score_from_vision >= 3:
                risk_level_from_vision = 'MODERATE'
                urgency_from_vision = 'MODERATE'
            else:
                risk_level_from_vision = 'LOW'
                urgency_from_vision = 'NON-URGENT'
        # If not set, calculate from score (should not happen if _assess_risk works correctly)
        elif not risk_level_from_vision or not urgency_from_vision:
            logger.warning(f"[RISK] Risk level or urgency not found in vision_analysis, calculating from score {risk_score_from_vision}")
            if risk_score_from_vision >= 5:
                risk_level_from_vision = 'HIGH'
                urgency_from_vision = 'URGENT'
            elif risk_score_from_vision >= 3:
                risk_level_from_vision = 'MODERATE'
                urgency_from_vision = 'MODERATE'
            else:
                risk_level_from_vision = 'LOW'
                urgency_from_vision = 'NON-URGENT'
        
        # If urgency not set, derive from risk_level
        if not urgency_from_vision:
            urgency_map = {
                'HIGH': 'URGENT',
                'MODERATE': 'MODERATE',
                'LOW': 'NON-URGENT'
            }
            urgency_from_vision = urgency_map.get(risk_level_from_vision, 'UNKNOWN')
        
        logger.info(f"[RISK] Extracted - Score: {risk_score_from_vision}/7, Level: {risk_level_from_vision}, Urgency: {urgency_from_vision}")
        
        # Build risk object for compatibility
        risk = {
            'risk_score': risk_score_from_vision,
            'score': risk_score_from_vision,  # Alias
            'risk_level': risk_level_from_vision,
            'level': risk_level_from_vision,  # Alias
            'urgency': urgency_from_vision,  # Urgency for database
            'risk_factors': risk_factors_from_vision,
            'factors': risk_factors_from_vision,  # Alias
            'interpretation': risk_interpretation,
            'color': risk_color
        }
        
        # Log risk data to debug score calculation
        logger.info("=" * 80)
        logger.info("RISK DATA EXTRACTION - DEBUG")
        logger.info("=" * 80)
        logger.info(f"[RISK] vision_analysis keys: {list(vision_analysis.keys())}")
        logger.info(f"[RISK] risk_score from vision_analysis: {risk_score_from_vision}")
        logger.info(f"[RISK] risk_level from vision_analysis: {vision_analysis.get('risk_level', 'NOT FOUND')}")
        logger.info(f"[RISK] urgency from vision_analysis: {vision_analysis.get('urgency', 'NOT FOUND')}")
        logger.info(f"[RISK] risk_factors from vision_analysis: {risk_factors_from_vision}")
        logger.info(f"[RISK] Built risk object: {risk}")
        logger.info(f"[RISK] Final risk_score: {risk.get('risk_score')}")
        logger.info(f"[RISK] Final urgency in risk object: {risk.get('urgency')}")
        logger.info("=" * 80)
        
        # Log data BEFORE saving
        logger.info("=" * 80)
        logger.info("BEFORE DATABASE SAVE - DATA LOGS")
        logger.info("=" * 80)
        logger.info(f"[DATA] Top pathology: {classification.get('top_pathology', 'N/A')}")
        logger.info(f"[DATA] Top confidence: {classification.get('top_confidence', 0.0)}")
        # Determine urgency before saving
        final_urgency = _determine_urgency_from_risk_score(risk, results)
        
        # CRITICAL: Ensure score is limited to 7 before saving
        raw_risk_score = int(risk.get('risk_score', risk.get('score', 0)))
        final_risk_score = min(raw_risk_score, 7)  # Force limit to 7
        
        # If score was limited, log warning
        if raw_risk_score > 7:
            logger.warning(f"[DATA] ⚠️ Score exceeded 7! Raw: {raw_risk_score}, Limited to: {final_risk_score}")
        
        logger.info(f"[DATA] Risk score (raw): {raw_risk_score}")
        logger.info(f"[DATA] Risk score (final): {final_risk_score}/7")
        logger.info(f"[DATA] Risk level: {risk.get('risk_level', risk.get('level', 'N/A'))}")
        logger.info(f"[DATA] Urgency from risk object: {risk.get('urgency', 'N/A')}")
        logger.info(f"[DATA] Urgency from results: {results.get('urgency', 'N/A')}")
        logger.info(f"[DATA] Final urgency to save: {final_urgency}")
        logger.info(f"[DATA] ✅ Risk assessment: score={final_risk_score}/7, urgency={final_urgency}")
        logger.info(f"[DATA] Medical report length: {len(results.get('medical_report', ''))}")
        logger.info(f"[DATA] Medical report preview: {results.get('medical_report', '')[:200]}...")
        logger.info(f"[DATA] Recommendations count: {len(results.get('recommendations', []))}")
        logger.info(f"[DATA] Recommendations: {results.get('recommendations', [])}")
        logger.info(f"[DATA] Visualization path: {vision_analysis.get('visualization_path', 'N/A')}")
        logger.info(f"[DATA] RAG context keys: {list(results.get('rag_context', {}).keys())}")
        logger.info("=" * 80)
        
        # Generate study_id and patient_id
        study_id = metadata.get('study_id', f"STUDY_{uuid.uuid4().hex[:12].upper()}")
        patient_id = metadata.get('patient_id', f"PATIENT_{uuid.uuid4().hex[:8].upper()}")
        
        # Get or create patient
        patient, _ = Patient.objects.get_or_create(
            patient_id=patient_id,
            defaults={
                'first_name': patient_context.get('first_name', ''),
                'last_name': patient_context.get('last_name', ''),
                'date_of_birth': patient_context.get('date_of_birth'),
                'gender': patient_context.get('gender', ''),
            }
        )
        
        # Create medical study (always create new, don't update)
        study = MedicalStudy.objects.create(
            patient=patient,
            study_id=study_id,
            study_date=datetime.now().date(),
            modality=metadata.get('modality', 'CR'),
            description=patient_context.get('description', ''),
            dicom_file_path=file_path,
        )
        
        # Convert numpy arrays to lists for JSON serialization
        classification_clean = convert_numpy_to_list(classification)
        segmentation_clean = convert_numpy_to_list(segmentation)
        rag_context_clean = convert_numpy_to_list(results.get('rag_context', {}))
        
        # Create analysis result (always create new, don't update)
        analysis_result = AnalysisResult.objects.create(
            study=study,
            top_pathology=classification.get('top_pathology', ''),
            top_confidence=float(classification.get('top_confidence', 0.0)),
            classification_data=classification_clean,
            num_nodules=int(segmentation.get('num_nodules', 0)),
            nodule_percentage=float(segmentation.get('nodule_percentage', 0.0)),
            segmentation_data=segmentation_clean,
            risk_score=final_risk_score,  # Use pre-limited score (max 7)
            risk_factors=risk.get('risk_factors', risk.get('factors', [])),
            urgency=final_urgency,  # Use pre-determined urgency
            medical_report=results.get('medical_report', ''),
            recommendations=results.get('recommendations', []),
            rag_context=rag_context_clean,
            visualization_path=vision_analysis.get('visualization_path', '').replace('\\', '/'),  # Convert backslashes to forward slashes
            interpretation=results.get('medical_report', '')[:500],  # Truncate for interpretation field
        )
        
        logger.info(f"[SAVE] Analysis saved to database: Study {study_id}, Result ID {analysis_result.id}")
        
        # Reload from DB and log what was actually saved
        saved_result = AnalysisResult.objects.get(id=analysis_result.id)
        logger.info("=" * 80)
        logger.info("AFTER DATABASE SAVE - VERIFICATION LOGS")
        logger.info("=" * 80)
        logger.info(f"[VERIFY] Top pathology: '{saved_result.top_pathology}'")
        logger.info(f"[VERIFY] Risk score: {saved_result.risk_score}/7")
        logger.info(f"[VERIFY] Urgency: '{saved_result.urgency}'")
        logger.info(f"[VERIFY] Risk score and urgency match: score={saved_result.risk_score}, urgency={saved_result.urgency}")
        
        # Verify score-urgency consistency
        expected_urgency = 'UNKNOWN'
        if saved_result.risk_score >= 5:
            expected_urgency = 'URGENT'
        elif saved_result.risk_score >= 3:
            expected_urgency = 'MODERATE'
        else:
            expected_urgency = 'NON-URGENT'
        
        if saved_result.urgency != expected_urgency:
            logger.warning(f"[VERIFY] ⚠️ Urgency mismatch! Expected {expected_urgency} for score {saved_result.risk_score}, got {saved_result.urgency}")
        else:
            logger.info(f"[VERIFY] ✅ Urgency matches score: {saved_result.risk_score}/7 → {saved_result.urgency}")
        logger.info(f"[VERIFY] Medical report length: {len(saved_result.medical_report)}")
        logger.info(f"[VERIFY] Medical report preview: {saved_result.medical_report[:200]}...")
        logger.info(f"[VERIFY] Recommendations count: {len(saved_result.recommendations)}")
        logger.info(f"[VERIFY] Visualization path: '{saved_result.visualization_path}'")
        logger.info(f"[VERIFY] Classification data keys: {list(saved_result.classification_data.keys()) if saved_result.classification_data else []}")
        logger.info(f"[VERIFY] Segmentation data keys: {list(saved_result.segmentation_data.keys()) if saved_result.segmentation_data else []}")
        
        # Count total reports
        total_reports = AnalysisResult.objects.count()
        logger.info(f"[VERIFY] Total reports in database: {total_reports}")
        logger.info("=" * 80)
        
        # Convert visualization path to web format
        viz_path_raw = vision_analysis.get('visualization_path', '')
        viz_path_web = viz_path_raw.replace('\\', '/') if viz_path_raw else ''
        viz_url = f"{settings.MEDIA_URL.rstrip('/')}/{viz_path_web}" if viz_path_web else None
        
        # Extract segmentation and RAG data for top-level access
        segmentation_data_top = {
            "num_nodules": int(segmentation.get('num_nodules', 0)),
            "nodule_percentage": float(segmentation.get('nodule_percentage', 0.0)),
            "confidence_mean": float(segmentation.get('confidence_mean', segmentation.get('confidence', 0.0))),
        }
        
        rag_context_top = results.get('rag_context', {})
        rag_documents = rag_context_top.get('documents', {})
        rag_results_list = rag_documents.get('results', []) if isinstance(rag_documents, dict) else []
        
        # Prepare response - Include medical_report at top level for frontend compatibility
        # CRITICAL: Use final_risk_score and final_urgency (already limited and calculated correctly)
        response_data = {
            "success": True,
            "id": str(analysis_result.id),
            "report_id": str(analysis_result.id),  # Alias for compatibility
            "study_id": study_id,
            # Top-level fields (for direct access in frontend)
            "top_pathology": classification.get('top_pathology', ''),
            "top_confidence": float(classification.get('top_confidence', 0.0)),
            "risk_score": final_risk_score,  # Use pre-limited score (max 7)
            "urgency": final_urgency,  # Use pre-determined urgency
            "medical_report": results.get('medical_report', ''),
            "recommendations": results.get('recommendations', []),
            "visualization_url": viz_url or f"{settings.MEDIA_URL.rstrip('/')}/{viz_path_web}" if viz_path_web else None,
            # Segmentation data at top level
            "segmentation": segmentation_data_top,
            "segmentation_data": segmentation_clean,  # Full segmentation data
            "num_nodules": segmentation_data_top["num_nodules"],  # Direct access
            "nodule_percentage": segmentation_data_top["nodule_percentage"],  # Direct access
            # RAG context at top level
            "rag_context": rag_context_top,
            "rag_guidelines": rag_context_top,  # Alias for compatibility
            # Nested structure (for backward compatibility)
            "results": {
                "vision_analysis": vision_analysis,
                "rag_context": rag_context_top,
                "medical_report": results.get('medical_report', ''),
                "recommendations": results.get('recommendations', []),
                "urgency": results.get('urgency', 'UNKNOWN'),
                "timestamp": results.get('timestamp', datetime.now().isoformat()),
            },
        }
        
        logger.info("=" * 80)
        logger.info("ANALYZE DICOM RESPONSE - DATA LOGS")
        logger.info("=" * 80)
        logger.info(f"[RESPONSE] Top pathology: '{response_data['top_pathology']}'")
        logger.info(f"[RESPONSE] Risk score: {response_data['risk_score']}/7")
        logger.info(f"[RESPONSE] Urgency: '{response_data['urgency']}'")
        logger.info(f"[RESPONSE] Medical report length: {len(response_data['medical_report'])}")
        logger.info(f"[RESPONSE] Visualization URL: '{response_data['visualization_url']}'")
        logger.info(f"[RESPONSE] Segmentation - Nodules: {response_data['num_nodules']}, Percentage: {response_data['nodule_percentage']:.2f}%")
        logger.info(f"[RESPONSE] RAG Context - Num docs: {rag_context_top.get('num_docs', 0)}, Query: '{rag_context_top.get('query', 'N/A')}'")
        logger.info("=" * 80)
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Analysis error: {e}", exc_info=True)
        return Response(
            {
                "error": "Analysis failed",
                "details": str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def chat(request):
    """
    Endpoint pour le chatbot de discussion sur les rapports médicaux
    
    Body (JSON):
    {
        "message": "Question de l'utilisateur",
        "report_id": "ID du rapport (optionnel)",
        "session_id": "ID de session (optionnel)",
        "report_data": { ... }  # Données du rapport (optionnel)
    }
    
    Returns:
        Réponse du chatbot
    """
    serializer = ChatRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {"error": "Invalid request", "details": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    message = serializer.validated_data['message']
    report_id = serializer.validated_data.get('report_id', '')
    session_id = serializer.validated_data.get('session_id', '')
    report_data = serializer.validated_data.get('report_data', {})
    
    # Generate session_id if not provided
    if not session_id:
        import uuid
        session_id = f"session_{uuid.uuid4().hex[:8]}"
    
    logger.info(f"Chat request - Report ID: {report_id}, Session: {session_id}")
    logger.info(f"Chat request - Report data provided: {bool(report_data)}")
    
    # If report_data is empty or incomplete, load from database
    if report_id and (not report_data or not report_data.get('top_pathology')):
        try:
            logger.info(f"Loading report {report_id} from database for chatbot context...")
            analysis_result = AnalysisResult.objects.get(id=report_id)
            
            # Build report_data from database with complete structure
            classification_data = analysis_result.classification_data or {}
            segmentation_data = analysis_result.segmentation_data or {}
            
            report_data = {
                'id': str(analysis_result.id),
                'report_id': str(analysis_result.id),
                'top_pathology': analysis_result.top_pathology or 'Unknown',
                'top_confidence': float(analysis_result.top_confidence or 0.0),
                'risk_score': int(analysis_result.risk_score or 0),
                'urgency': analysis_result.urgency or 'UNKNOWN',
                'risk_level': analysis_result.urgency or 'UNKNOWN',  # Alias
                'num_nodules': int(analysis_result.num_nodules or 0),
                'nodule_percentage': float(analysis_result.nodule_percentage or 0.0),
                'medical_report': analysis_result.medical_report or '',
                'recommendations': analysis_result.recommendations or [],
                'vision_analysis': {
                    'classification': {
                        'top_pathology': analysis_result.top_pathology or 'Unknown',
                        'top_confidence': float(analysis_result.top_confidence or 0.0),
                        **classification_data
                    },
                    'segmentation': {
                        'num_nodules': int(analysis_result.num_nodules or 0),
                        'nodule_percentage': float(analysis_result.nodule_percentage or 0.0),
                        **segmentation_data
                    },
                    'risk_score': int(analysis_result.risk_score or 0),
                    'score': int(analysis_result.risk_score or 0),  # Alias
                    'risk_level': analysis_result.urgency or 'UNKNOWN',
                    'level': analysis_result.urgency or 'UNKNOWN',  # Alias
                    'urgency': analysis_result.urgency or 'UNKNOWN',
                    'metadata': {
                        'patient_id': analysis_result.study.patient.patient_id if analysis_result.study and analysis_result.study.patient else 'Unknown'
                    }
                }
            }
            
            logger.info(f"Loaded report from DB - Risk: {report_data['risk_score']}/7, Pathology: {report_data['top_pathology']}, Nodules: {report_data['num_nodules']}")
        except AnalysisResult.DoesNotExist:
            logger.warning(f"Report {report_id} not found in database")
            report_data = {}
        except Exception as e:
            logger.error(f"Error loading report {report_id} from database: {e}", exc_info=True)
            report_data = {}
    
    try:
        # Determine LLM provider from settings (default to 'openai')
        llm_provider = getattr(settings, 'LLM_PROVIDER', 'openai')
        
        # If 'auto', try to detect based on available API keys
        # ReportChatbot supports: 'claude' and 'openai'
        if llm_provider == 'auto':
            # Try providers in order: OpenAI → Claude
            if hasattr(settings, 'OPENAI_API_KEY') and getattr(settings, 'OPENAI_API_KEY', None):
                llm_provider = 'openai'
            elif hasattr(settings, 'ANTHROPIC_API_KEY') and getattr(settings, 'ANTHROPIC_API_KEY', None):
                llm_provider = 'claude'
            else:
                # Default to openai if nothing is configured
                llm_provider = 'openai'
        
        logger.info(f"Chat: Using {llm_provider.capitalize()} as LLM provider")
        
        # Initialize chatbot
        chatbot = ReportChatbot(llm_provider=llm_provider)
        
        # Get conversation history if session_id is provided
        conversation_history = None
        if session_id:
            conversation_history = conversation_manager.get_history(session_id)
        
        # Generate response
        response_text = chatbot.chat(
            user_message=message,
            report_context=report_data,
            conversation_history=conversation_history
        )
        
        # Save conversation history
        if session_id:
            conversation_manager.add_message(session_id, 'user', message)
            conversation_manager.add_message(session_id, 'assistant', response_text)
        
        logger.info("Chat response generated successfully")
        
        return Response(
            {
                "message": response_text,
                "response": response_text,  # Also include 'response' for frontend compatibility
                "session_id": session_id
            },
            status=status.HTTP_200_OK
        )
        
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        return Response(
            {
                "error": "Chat failed",
                "details": str(e),
                "message": "I apologize, but I encountered an error processing your question. Please try again."
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def reports_list(request):
    """
    Endpoint pour récupérer la liste de tous les rapports
    
    Returns:
        Liste des rapports avec métadonnées
    """
    logger.info("=" * 80)
    logger.info("GET REPORTS LIST - REQUEST RECEIVED")
    logger.info("=" * 80)
    logger.info(f"[REQUEST] Method: {request.method}")
    logger.info(f"[REQUEST] Path: {request.path}")
    logger.info(f"[REQUEST] Full path: {request.get_full_path()}")
    logger.info(f"[REQUEST] Remote addr: {request.META.get('REMOTE_ADDR', 'N/A')}")
    logger.info(f"[REQUEST] User agent: {request.META.get('HTTP_USER_AGENT', 'N/A')}")
    logger.info("=" * 80)
    
    try:
        # Get all analysis results ordered by creation date (newest first)
        analysis_results = AnalysisResult.objects.select_related('study', 'study__patient').all().order_by('-created_at')
        
        logger.info("=" * 80)
        logger.info("GET REPORTS LIST - DATA LOGS")
        logger.info("=" * 80)
        logger.info(f"[REPORTS LIST] Total reports in DB: {analysis_results.count()}")
        
        reports = []
        for result in analysis_results:
            # Use stored urgency, not recalculated
            urgency = result.urgency or _get_urgency_from_risk(result.risk_score)
            
            report_item = {
                'id': str(result.id),
                'study_id': result.study.study_id if result.study else '',
                'patient_id': result.study.patient.patient_id if result.study and result.study.patient else '',
                'date': result.created_at.isoformat(),
                'top_pathology': result.top_pathology or 'N/A',
                'top_confidence': float(result.top_confidence) if result.top_confidence else 0.0,
                'risk_score': int(result.risk_score) if result.risk_score else 0,
                'num_nodules': int(result.num_nodules) if result.num_nodules else 0,
                'nodule_percentage': float(result.nodule_percentage) if result.nodule_percentage else 0.0,
                'status': urgency or 'UNKNOWN',  # Use stored urgency
                'urgency': urgency or 'UNKNOWN',  # Also include as urgency for compatibility
            }
            
            reports.append(report_item)
            
            logger.info(f"[REPORTS LIST] Report ID {result.id}: pathology='{report_item['top_pathology']}', risk={report_item['risk_score']}/7, urgency='{report_item['urgency']}'")
        
        logger.info(f"[REPORTS LIST] Returning {len(reports)} reports")
        logger.info("=" * 80)
        
        return Response({
            "success": True,
            "count": len(reports),
            "reports": reports
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error fetching reports list: {e}", exc_info=True)
        return Response(
            {
                "error": "Failed to fetch reports",
                "details": str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def report_detail(request, report_id):
    """
    Endpoint pour récupérer un rapport spécifique par son ID
    
    Args:
        report_id: ID du rapport (AnalysisResult ID)
    
    Returns:
        Données complètes du rapport
    """
    logger.info("=" * 80)
    logger.info("GET REPORT DETAIL - REQUEST RECEIVED")
    logger.info("=" * 80)
    logger.info(f"[REQUEST] Report ID: {report_id}")
    logger.info(f"[REQUEST] Method: {request.method}")
    logger.info(f"[REQUEST] Path: {request.path}")
    logger.info(f"[REQUEST] Full path: {request.get_full_path()}")
    logger.info(f"[REQUEST] Remote addr: {request.META.get('REMOTE_ADDR', 'N/A')}")
    logger.info(f"[REQUEST] User agent: {request.META.get('HTTP_USER_AGENT', 'N/A')}")
    logger.info("=" * 80)
    
    try:
        # Try to get by ID first
        try:
            analysis_result = AnalysisResult.objects.select_related('study', 'study__patient').get(id=report_id)
        except (AnalysisResult.DoesNotExist, ValueError):
            # Try to find by study_id if ID doesn't work
            try:
                study = MedicalStudy.objects.get(study_id=report_id)
                analysis_result = study.analysis_result
            except (MedicalStudy.DoesNotExist, AnalysisResult.DoesNotExist):
                return Response(
                    {"error": f"Report not found: {report_id}"},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # Log data being returned
        logger.info("=" * 80)
        logger.info("GET REPORT DETAIL - DATA LOGS")
        logger.info("=" * 80)
        logger.info(f"[RETURN] Top pathology: '{analysis_result.top_pathology}'")
        logger.info(f"[RETURN] Risk score: {analysis_result.risk_score}/7")
        logger.info(f"[RETURN] Urgency: '{analysis_result.urgency}'")
        logger.info(f"[RETURN] Medical report length: {len(analysis_result.medical_report)}")
        logger.info(f"[RETURN] Medical report preview: {analysis_result.medical_report[:200]}...")
        logger.info(f"[RETURN] Recommendations count: {len(analysis_result.recommendations)}")
        # Convert visualization path to web format
        viz_path_web = analysis_result.visualization_path.replace('\\', '/') if analysis_result.visualization_path else ''
        viz_url = f"{settings.MEDIA_URL.rstrip('/')}/{viz_path_web}" if viz_path_web else None
        
        logger.info(f"[RETURN] Visualization path (raw): '{analysis_result.visualization_path}'")
        logger.info(f"[RETURN] Visualization path (web): '{viz_path_web}'")
        logger.info(f"[RETURN] Visualization URL: '{viz_url}'")
        logger.info(f"[RETURN] Classification data keys: {list(analysis_result.classification_data.keys()) if analysis_result.classification_data else []}")
        logger.info(f"[RETURN] Segmentation data keys: {list(analysis_result.segmentation_data.keys()) if analysis_result.segmentation_data else []}")
        logger.info(f"[RETURN] RAG context keys: {list(analysis_result.rag_context.keys()) if analysis_result.rag_context else []}")
        logger.info("=" * 80)
        
        # Build full report data with ALL fields at top level (not nested)
        report_data = {
            'id': str(analysis_result.id),
            'study_id': analysis_result.study.study_id,
            'patient_id': analysis_result.study.patient.patient_id,
            'date': analysis_result.created_at.isoformat(),
            # Top-level fields (direct access, not nested)
            'top_pathology': analysis_result.top_pathology or '',
            'top_confidence': analysis_result.top_confidence,
            'risk_score': analysis_result.risk_score,
            'risk_factors': analysis_result.risk_factors or [],
            'num_nodules': analysis_result.num_nodules,
            'nodule_percentage': analysis_result.nodule_percentage,
            'urgency': analysis_result.urgency or 'UNKNOWN',  # Use stored urgency, not recalculated
            'status': analysis_result.urgency or 'UNKNOWN',  # Alias for compatibility
            'interpretation': analysis_result.interpretation or '',
            'medical_report': analysis_result.medical_report or '',  # Full medical report
            'recommendations': analysis_result.recommendations or [],  # Recommendations list
            # Nested data objects
            'classification_data': analysis_result.classification_data or {},
            'segmentation_data': analysis_result.segmentation_data or {},
            'rag_context': analysis_result.rag_context or {},  # RAG context
            # Visualization
            'visualization_path': viz_path_web,
            'visualization_url': viz_url,
        }
        
        # Log final response structure for verification
        logger.info(f"[RETURN] Final response - top_pathology: '{report_data['top_pathology']}', risk_score: {report_data['risk_score']}, urgency: '{report_data['urgency']}'")
        logger.info(f"[RETURN] Final response - medical_report length: {len(report_data['medical_report'])}, visualization_url: '{report_data['visualization_url']}'")
        
        return Response({
            "success": True,
            "report": report_data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error fetching report detail: {e}", exc_info=True)
        return Response(
            {
                "error": "Failed to fetch report",
                "details": str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def _get_urgency_from_risk(risk_score):
    """Helper function to determine urgency from risk score"""
    if risk_score >= 6:
        return "URGENT"
    elif risk_score >= 3:
        return "ROUTINE"
    else:
        return "NON-URGENT"


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Endpoint de vérification de santé du système
    """
    try:
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

        return JsonResponse({
            "status": "healthy",
            "service": "medical-ai-agent-backend",
            "database": "ok",
            "api": "ok"
        })
    except Exception as e:
        logger.error("Health check failed: %s", e, exc_info=True)
        return JsonResponse({
            "status": "unhealthy",
            "error": str(e)
        }, status=500)

