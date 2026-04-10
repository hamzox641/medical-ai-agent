import axios from 'axios';

// Instance Axios configurée pour passer par le proxy Vite (`/api` -> backend http://localhost:8000)
const apiClient = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Analyse un fichier DICOM côté backend.
 * 
 * Upload le fichier directement et lance l'analyse complète avec LLM et RAG.
 *
 * @param {File} dicomFile - Fichier DICOM sélectionné
 * @param {Object} patientContext - Contexte patient (age, symptoms, history, etc.)
 * @returns {Promise<Object>} - Résultat brut du backend avec rapport médical
 */
export async function analyzeDicom(dicomFile, patientContext = {}) {
  // Créer FormData pour uploader le fichier
  const formData = new FormData();
  formData.append('file', dicomFile);
  formData.append('patient_context', JSON.stringify(patientContext));

  // Utiliser un client séparé pour l'upload (sans Content-Type header pour laisser le navigateur le définir)
  const uploadClient = axios.create({
    baseURL: '/api',
    // Ne pas définir Content-Type - le navigateur le fera automatiquement avec la boundary
  });

  const response = await uploadClient.post('/v1/analyze/dicom/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  
  // On renvoie directement les données de la réponse
  return response.data;
}

/**
 * Envoie un message au chatbot pour un report donné.
 *
 * @param {string} message - Message de l'utilisateur
 * @param {string} reportId - Identifiant du rapport
 * @param {string} sessionId - Identifiant de session de chat
 * @param {Object} reportData - Données complètes du rapport (optionnel, récupéré depuis l'API si non fourni)
 * @returns {Promise<Object>} - Réponse du chatbot
 */
export async function sendChatMessage(message, reportId, sessionId, reportData = null) {
  // Si reportData n'est pas fourni, récupérer depuis l'API
  if (!reportData && reportId) {
    try {
      console.log('📡 Fetching report data for chat from API:', reportId);
      const reportResponse = await getReportDetail(reportId);
      // getReportDetail returns { success: true, report: {...} }
      reportData = reportResponse.report || reportResponse.data?.report || reportResponse.data || reportResponse;
      console.log('✅ Fetched report data:', reportData);
    } catch (e) {
      console.warn('Could not load report data from API:', e);
    }
  }

  // Extract report data - handle multiple possible structures
  // Frontend may pass reportData directly (from Analysis page) or from API response
  let reportContext = {};
  if (reportData) {
    // If reportData has 'report' key (from API), use it
    if (reportData.report) {
      reportContext = reportData.report;
    }
    // If reportData has 'results' key (nested structure), use it
    else if (reportData.results) {
      reportContext = reportData.results;
    }
    // Otherwise use reportData directly
    else {
      reportContext = reportData;
    }
  }
  
  console.log('📤 Chat API - Report context being sent:', {
    report_id: reportContext.id || reportContext.report_id,
    risk_score: reportContext.risk_score,
    top_pathology: reportContext.top_pathology,
    num_nodules: reportContext.num_nodules,
    nodule_percentage: reportContext.nodule_percentage,
    has_vision_analysis: !!reportContext.vision_analysis,
    keys: Object.keys(reportContext)
  });

  const payload = {
    message,
    report_id: reportId || '',
    session_id: sessionId || '',
    report_data: reportContext,
  };

  const response = await apiClient.post('/v1/chat/', payload);
  return response.data;
}

/**
 * Récupère la liste de tous les rapports depuis la base de données
 * 
 * @returns {Promise<Object>} - Liste des rapports avec count et reports array
 */
export async function getReportsList() {
  const url = '/v1/reports/';
  console.log('📡 [API] getReportsList - Calling:', url);
  console.log('📡 [API] Full URL will be:', `/api${url}`);
  console.log('📡 [API] Base URL:', apiClient.defaults.baseURL);
  
  try {
    const response = await apiClient.get(url);
    console.log('✅ [API] getReportsList - Response received:', response.status);
    console.log('✅ [API] Response data:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ [API] getReportsList - Error:', error);
    console.error('❌ [API] Error message:', error.message);
    console.error('❌ [API] Error code:', error.code);
    console.error('❌ [API] Error response:', error.response);
    console.error('❌ [API] Error config:', error.config);
    throw error;
  }
}

/**
 * Récupère un rapport spécifique par son ID depuis la base de données
 * 
 * @param {string} reportId - ID du rapport (AnalysisResult ID)
 * @returns {Promise<Object>} - Données complètes du rapport
 */
export async function getReportDetail(reportId) {
  const url = `/v1/reports/${reportId}/`;
  console.log('📡 [API] getReportDetail - Calling:', url);
  console.log('📡 [API] Full URL will be:', `/api${url}`);
  console.log('📡 [API] Base URL:', apiClient.defaults.baseURL);
  
  try {
    const response = await apiClient.get(url);
    console.log('✅ [API] getReportDetail - Response received:', response.status);
    console.log('✅ [API] Response data:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ [API] getReportDetail - Error:', error);
    console.error('❌ [API] Error message:', error.message);
    console.error('❌ [API] Error code:', error.code);
    console.error('❌ [API] Error response:', error.response);
    console.error('❌ [API] Error config:', error.config);
    throw error;
  }
}




