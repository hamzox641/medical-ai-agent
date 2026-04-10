import { useEffect, useState } from 'react';
import { useParams, useLocation, useNavigate } from 'react-router-dom';
import { getReportDetail } from '../services/api';
import DicomViewer from '../components/DicomViewer';
import ChatWidget from '../components/ChatWidget';

const Analysis = () => {
  const { reportId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const [reportData, setReportData] = useState(location.state?.reportData || null);
  const [loading, setLoading] = useState(!reportData);

  // Debug logging - Component mounted
  useEffect(() => {
    console.log('🔍 Analysis page mounted');
    console.log('📍 Current URL:', window.location.pathname);
    console.log('📦 Location state:', location.state);
    console.log('🆔 Report ID from URL:', reportId);
    console.log('📦 Initial reportData:', reportData ? 'EXISTS' : 'NULL');
    console.log('🔄 Loading state:', loading);
  }, []);

  // Debug logging - Data changes
  useEffect(() => {
    console.log('=== Analysis Component Debug ===');
    console.log('🆔 reportId:', reportId);
    console.log('📍 location.state:', location.state);
    console.log('📦 reportData:', reportData);
    console.log('📊 reportData?.results:', reportData?.results);
    
    if (reportData) {
      console.log('✅ Report data received');
      console.log('📋 Data structure:', {
        hasResults: !!reportData.results,
        hasSuccess: !!reportData.success,
        hasReportId: !!reportData.report_id,
        resultsType: typeof reportData.results,
        resultsKeys: reportData.results ? Object.keys(reportData.results) : []
      });
    } else {
      console.warn('⚠️ No report data in location.state');
    }
  }, [reportId, location.state, reportData]);

  useEffect(() => {
    // Si on a les données dans location.state, les utiliser directement
    if (reportData) {
      console.log('✅ Using report data from navigation state');
      setLoading(false);
      return;
    }
    
    // Sinon, récupérer depuis l'API
    if (reportId) {
      console.log('📡 Loading report from API, ID:', reportId);
      setLoading(true);
      
      getReportDetail(reportId)
        .then((response) => {
          console.log('✅ API response:', response);
          // La réponse API a la structure: { success: true, report: {...} }
          // Extraire le rapport depuis response.report
          const report = response.report || response.data?.report || response.data || response;
          console.log('📦 Parsed report data:', report);
          console.log('📦 Report structure:', {
            top_pathology: report?.top_pathology,
            risk_score: report?.risk_score,
            urgency: report?.urgency,
            medical_report_length: report?.medical_report?.length,
            visualization_url: report?.visualization_url,
            has_results: !!report?.results,
            results_keys: report?.results ? Object.keys(report.results) : [],
            has_segmentation: !!report?.segmentation,
            has_segmentation_data: !!report?.segmentation_data,
            has_rag_context: !!report?.rag_context
          });
          // Si les données sont dans results, les extraire au niveau racine pour compatibilité
          if (report.results && !report.top_pathology) {
            const results = report.results;
            const visionAnalysis = results.vision_analysis || {};
            const classification = visionAnalysis.classification || {};
            const segmentation = visionAnalysis.segmentation || {};
            
            // Extraire les données au niveau racine
            report.top_pathology = classification.top_pathology || report.top_pathology || '';
            report.risk_score = visionAnalysis.risk_score || report.risk_score || 0;
            report.medical_report = results.medical_report || report.medical_report || '';
            report.recommendations = results.recommendations || report.recommendations || [];
            report.urgency = results.urgency || report.urgency || 'UNKNOWN';
            report.visualization_url = report.visualization_url || visionAnalysis.visualization_path || '';
            // Extract segmentation
            report.segmentation = report.segmentation || segmentation;
            report.segmentation_data = report.segmentation_data || segmentation;
            report.num_nodules = report.num_nodules || segmentation.num_nodules || 0;
            report.nodule_percentage = report.nodule_percentage || segmentation.nodule_percentage || 0;
            // Extract RAG context
            report.rag_context = report.rag_context || results.rag_context || {};
          }
          console.log('📦 Final report data:', {
            top_pathology: report?.top_pathology,
            risk_score: report?.risk_score,
            urgency: report?.urgency,
            medical_report_length: report?.medical_report?.length,
            visualization_url: report?.visualization_url,
            segmentation: report?.segmentation,
            num_nodules: report?.num_nodules,
            nodule_percentage: report?.nodule_percentage,
            rag_context: report?.rag_context
          });
          // Stocker le rapport directement (pas dans une structure imbriquée)
          setReportData(report);
          setLoading(false);
        })
        .catch((error) => {
          console.error('❌ API error:', error);
          console.error('❌ Error details:', error.response?.data || error.message);
          setLoading(false);
        });
    } else {
      console.warn('⚠️ No report ID provided');
      setLoading(false);
    }
  }, [reportId, location.state]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <svg className="animate-spin h-12 w-12 text-blue-500 mx-auto mb-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          <p className="text-gray-400">Loading analysis...</p>
        </div>
      </div>
    );
  }

  // If no report data at all, show error message
  if (!reportData) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center bg-gray-800 rounded-xl border border-red-500/50 p-8 max-w-2xl">
          <h2 className="text-2xl font-bold text-red-400 mb-4">No Analysis Data Found</h2>
          <p className="text-gray-300 mb-4">
            The analysis data could not be loaded. This might happen if:
          </p>
          <ul className="text-left text-gray-400 space-y-2 mb-6">
            <li>• The page was refreshed and the data was lost</li>
            <li>• The analysis failed to complete</li>
            <li>• There was an error during navigation</li>
          </ul>
          <div className="space-x-4">
            <button
              onClick={() => navigate('/new-analysis')}
              className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
            >
              Start New Analysis
            </button>
            <button
              onClick={() => navigate('/history')}
              className="px-6 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition-colors"
            >
              View History
            </button>
          </div>
        </div>
      </div>
    );
  }

  // L'API renvoie les données au niveau racine dans reportData
  // Structure: { top_pathology, risk_score, urgency, medical_report, visualization_url, ... }
  
  // Lire directement depuis reportData (niveau racine)
  const topPathology = reportData?.top_pathology || '';
  const riskScore = reportData?.risk_score || 0;
  const urgency = reportData?.urgency || reportData?.status || 'UNKNOWN';
  const medicalReport = reportData?.medical_report || '';
  const recommendations = reportData?.recommendations || [];
  const visualizationUrl = reportData?.visualization_url || reportData?.visualization_path || '';
  
  // Données imbriquées (si disponibles)
  const classificationData = reportData?.classification_data || {};
  // Try multiple sources for segmentation
  const segmentationData = reportData?.segmentation_data || reportData?.segmentation || {};
  // Try multiple sources for RAG context
  const ragContext = reportData?.rag_context || reportData?.rag_guidelines || {};
  
  // Extraire les données de classification et segmentation depuis les objets imbriqués
  const classification = classificationData || {};
  // Use segmentation from multiple possible sources
  const segmentation = segmentationData || reportData?.segmentation || {};
  
  // Log segmentation and RAG data for debugging
  console.log('🔍 Segmentation data check:', {
    segmentation: segmentation,
    segmentationData: segmentationData,
    reportData_segmentation: reportData?.segmentation,
    num_nodules: reportData?.num_nodules,
    nodule_percentage: reportData?.nodule_percentage,
    hasSegmentation: !!(segmentation && Object.keys(segmentation).length > 0)
  });
  
  console.log('🔍 RAG context check:', {
    ragContext: ragContext,
    reportData_rag_context: reportData?.rag_context,
    num_docs: ragContext?.num_docs,
    query: ragContext?.query,
    documents: ragContext?.documents,
    hasRAGContext: !!(ragContext && Object.keys(ragContext).length > 0)
  });
  
  // Le composant DicomViewer construit déjà l'URL complète, donc on passe juste le chemin relatif
  const visualizationPath = visualizationUrl;
  
  // Utiliser l'urgency du backend directement (pas de recalcul)
  const riskLevelFromBackend = urgency;
  
  // Debug: vérifier les données extraites
  console.log('=== Data Extraction Debug ===');
  console.log('Full reportData:', reportData);
  console.log('Top pathology:', topPathology);
  console.log('Risk score:', riskScore);
  console.log('Urgency:', urgency);
  console.log('Medical report check:', {
    'reportData.medical_report exists': !!reportData?.medical_report,
    'medicalReport length': medicalReport.length,
    'medicalReport preview': medicalReport ? medicalReport.substring(0, 100) : 'EMPTY'
  });
  console.log('recommendations:', recommendations);
  console.log('visualizationUrl (raw):', visualizationUrl);
  console.log('visualizationPath (full):', visualizationPath);
  console.log('classification_data:', classificationData);
  console.log('segmentation_data:', segmentationData);

  // Map urgency from backend (NON-URGENT/MODERATE/URGENT) to display format (LOW/MEDIUM/HIGH)
  const urgencyMap = {
    'URGENT': 'HIGH',
    'MODERATE': 'MEDIUM',
    'ROUTINE': 'MEDIUM',
    'NON-URGENT': 'LOW',
    'HIGH': 'HIGH',
    'MEDIUM': 'MEDIUM',
    'LOW': 'LOW'
  };
  
  // Determine risk level from urgency (ALWAYS use backend urgency, never recalculate from score)
  const riskScorePercent = (riskScore / 7) * 100;
  const getRiskLevel = (backendUrgency) => {
    // Map backend urgency to display level
    const mappedLevel = urgencyMap[backendUrgency] || 'LOW';
    
    console.log(`[RISK LEVEL] Backend urgency: ${backendUrgency}, Mapped level: ${mappedLevel}`);
    
    if (mappedLevel === 'HIGH') {
      return {
        level: 'HIGH',
        color: 'red',
        bg: 'bg-red-900/30',
        border: 'border-red-500',
        badgeBg: 'bg-red-500/20',
        badgeText: 'text-red-400',
        badgeBorder: 'border-red-500/50',
        gradientFrom: 'from-red-500',
        gradientTo: 'to-red-600',
        shadowColor: 'shadow-red-500/20'
      };
    } else if (mappedLevel === 'MEDIUM') {
      return {
        level: 'MEDIUM',
        color: 'yellow',
        bg: 'bg-yellow-900/30',
        border: 'border-yellow-500',
        badgeBg: 'bg-yellow-500/20',
        badgeText: 'text-yellow-400',
        badgeBorder: 'border-yellow-500/50',
        gradientFrom: 'from-yellow-500',
        gradientTo: 'to-yellow-600',
        shadowColor: 'shadow-yellow-500/20'
      };
    } else {
      return {
        level: 'LOW',
        color: 'green',
        bg: 'bg-green-900/30',
        border: 'border-green-500',
        badgeBg: 'bg-green-500/20',
        badgeText: 'text-green-400',
        badgeBorder: 'border-green-500/50',
        gradientFrom: 'from-green-500',
        gradientTo: 'to-green-600',
        shadowColor: 'shadow-green-500/20'
      };
    }
  };

  // ALWAYS use urgency from backend (never recalculate from score)
  const riskInfo = getRiskLevel(urgency);

  // Get top pathology (depuis classification_data ou directement)
  const topPathologyDisplay = topPathology || classification.top_pathology || classification.top_prediction || 'N/A';
  const topConfidence = classification.top_confidence || reportData?.top_confidence || 0;
  const top5 = classification.top5 || classification.top5_predictions || classification.predictions || [];

  // Vérifier qu'on a au moins quelques données avant de rendre
  const hasAnyData = !!topPathology ||
                     !!medicalReport ||
                     !!visualizationPath ||
                     riskScore > 0 ||
                     !!(classificationData && Object.keys(classificationData).length > 0) ||
                     !!(segmentationData && Object.keys(segmentationData).length > 0);
  
  console.log('🎨 Rendering sections...');
  console.log('=== Render Check ===');
  console.log('✅ hasAnyData:', hasAnyData);
  console.log('📦 reportData exists:', !!reportData);
  console.log('🔬 classification_data exists:', !!(classificationData && Object.keys(classificationData).length > 0));
  console.log('✂️ segmentation_data exists:', !!(segmentationData && Object.keys(segmentationData).length > 0));
  console.log('📄 medicalReport exists:', !!medicalReport);
  console.log('🖼️ visualizationPath exists:', !!visualizationPath);
  
  // Section visibility checks
  console.log('=== Section Visibility ===');
  console.log('Section visible - Classification:', !!topPathologyDisplay || (top5 && top5.length > 0));
  console.log('Section visible - Segmentation:', !!(segmentation.num_nodules !== undefined || segmentation.nodule_percentage !== undefined || reportData?.num_nodules !== undefined));
  console.log('Section visible - Medical Report:', !!medicalReport && medicalReport.length > 0);
  console.log('Section visible - Risk Assessment:', !!riskScore || !!urgency);
  console.log('Section visible - Recommendations:', !!(recommendations && recommendations.length > 0));
  console.log('Section visible - RAG Guidelines:', !!(ragContext && Object.keys(ragContext).length > 0));
  
  // TOUJOURS rendre quelque chose, même si les données sont partielles
  // Ne jamais retourner null ou un div vide

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Analysis Report</h1>
          <p className="text-gray-400">Report ID: {reportId || 'N/A'}</p>
        </div>
        <div className="space-x-2">
          <button
            onClick={() => navigate('/new-analysis')}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
          >
            New Analysis
          </button>
          <button
            onClick={() => navigate('/history')}
            className="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition-colors"
          >
            History
          </button>
        </div>
      </div>

      {/* Two Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left Column - Image Viewer */}
        <div className="space-y-6">
          <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
            <h2 className="text-xl font-semibold text-white mb-4">DICOM Visualization</h2>
            <DicomViewer imagePath={visualizationUrl || visualizationPath || reportData?.visualization_url || reportData?.visualization_path} />
          </div>
        </div>

        {/* Right Column - Results Cards */}
        <div className="space-y-6">
          {/* Risk Score Card */}
          <div className={`bg-gray-800 rounded-xl border-2 ${riskInfo.border} p-6 transition-all duration-300 hover:shadow-lg ${riskInfo.shadowColor}`}>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold text-white">Risk Assessment</h2>
              <span className={`px-3 py-1 rounded-full text-sm font-bold ${riskInfo.badgeBg} ${riskInfo.badgeText} border ${riskInfo.badgeBorder}`}>
                {riskInfo.level}
              </span>
            </div>
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-gray-400">Risk Score</span>
                <span className="text-2xl font-bold text-white">{riskScore}/7</span>
              </div>
              <div className="w-full bg-gray-700 rounded-full h-3 overflow-hidden">
                <div
                  className={`h-3 bg-gradient-to-r ${riskInfo.gradientFrom} ${riskInfo.gradientTo} transition-all duration-500`}
                  style={{ width: `${riskScorePercent}%` }}
                />
              </div>
              <p className="text-xs text-gray-500 mt-1">Level: {urgency || riskInfo.level}</p>
            </div>
          </div>

          {/* Classification Card */}
          <div className="bg-gray-800 rounded-xl border border-gray-700 p-6 transition-all duration-300 hover:shadow-lg hover:shadow-blue-500/10">
            <h2 className="text-xl font-semibold text-white mb-4">Classification</h2>
            <div className="space-y-3">
              <div className="bg-gray-700/50 rounded-lg p-4">
                <p className="text-sm text-gray-400 mb-1">Top Pathology</p>
                <p className="text-lg font-semibold text-white">{topPathologyDisplay}</p>
              </div>
              {top5 && top5.length > 0 ? (
                <div>
                  <p className="text-sm text-gray-400 mb-2">Top 5 Predictions</p>
                  <div className="space-y-2">
                    {top5.slice(0, 5).map((pred, index) => {
                      const pathology = Array.isArray(pred) ? pred[0] : (pred.label || pred.name || pred.pathology || pred);
                      const confidence = Array.isArray(pred) ? pred[1] : (pred.confidence || pred.score || 0);
                      return (
                        <div key={index} className="flex items-center justify-between bg-gray-700/50 rounded-lg p-3">
                          <span className="text-white">{pathology}</span>
                          <span className="text-blue-400 font-medium">
                            {(confidence * 100).toFixed(1)}%
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              ) : null}
            </div>
          </div>

          {/* Segmentation Card */}
          {(() => {
            // Try multiple sources for segmentation data
            const segData = segmentation || segmentationData || reportData?.segmentation || reportData?.segmentation_data || {};
            const numNodules = segData.num_nodules ?? reportData?.num_nodules ?? 0;
            const nodulePct = segData.nodule_percentage ?? reportData?.nodule_percentage ?? 0;
            const confidence = segData.confidence_mean ?? segData.confidence ?? null;
            
            // Show section if we have any segmentation data
            const hasSegmentationData = numNodules > 0 || nodulePct > 0 || confidence !== null;
            
            return hasSegmentationData ? (
              <div className="bg-gray-800 rounded-xl border border-gray-700 p-6 transition-all duration-300 hover:shadow-lg hover:shadow-purple-500/10">
                <h2 className="text-xl font-semibold text-white mb-4">Segmentation</h2>
                <div className="space-y-3">
                  {numNodules !== undefined && numNodules !== null ? (
                    <div className="bg-gray-700/50 rounded-lg p-4">
                      <p className="text-sm text-gray-400 mb-1">Detected Nodules</p>
                      <p className="text-2xl font-bold text-white">{numNodules}</p>
                    </div>
                  ) : null}
                  {nodulePct !== undefined && nodulePct !== null && nodulePct > 0 ? (
                    <div className="bg-gray-700/50 rounded-lg p-4">
                      <p className="text-sm text-gray-400 mb-1">Affected Area</p>
                      <p className="text-2xl font-bold text-white">{nodulePct.toFixed(1)}%</p>
                    </div>
                  ) : null}
                  {confidence !== null && confidence !== undefined ? (
                    <div className="bg-gray-700/50 rounded-lg p-4">
                      <p className="text-sm text-gray-400 mb-1">Average Confidence</p>
                      <p className="text-2xl font-bold text-white">{(confidence * 100).toFixed(1)}%</p>
                    </div>
                  ) : null}
                </div>
              </div>
            ) : null;
          })()}
        </div>
      </div>

      {/* Medical Report Section */}
      <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-white">Medical Report</h2>
          {urgency ? (
            <span className={`px-3 py-1 rounded-full text-sm font-bold ${
              urgency === 'URGENT' ? 'bg-red-500/20 text-red-400 border border-red-500/50' :
              urgency === 'ROUTINE' ? 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/50' :
              'bg-green-500/20 text-green-400 border border-green-500/50'
            }`}>
              {urgency}
            </span>
          ) : null}
        </div>
        <div className="space-y-4">
          {medicalReport ? (
            <div className="bg-gray-700/30 rounded-lg p-4">
              <p className="text-gray-300 whitespace-pre-wrap leading-relaxed">{medicalReport}</p>
            </div>
          ) : (
            <p className="text-gray-400 italic">No detailed report available. Analysis data is displayed above.</p>
          )}
          
          {recommendations && recommendations.length > 0 ? (
            <div className="mt-4">
              <h3 className="text-sm font-semibold text-gray-400 mb-2 uppercase">Recommendations</h3>
              <ul className="space-y-2">
                {recommendations.map((rec, index) => (
                  <li key={index} className="flex items-start bg-gray-700/30 rounded-lg p-3">
                    <span className="text-blue-400 mr-2">•</span>
                    <span className="text-gray-300">{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          ) : null}
        </div>
      </div>

      {/* Guidelines Section (RAG) */}
      {(() => {
        // Try multiple sources for RAG context
        const rag = ragContext && Object.keys(ragContext).length > 0 
          ? ragContext 
          : (reportData?.rag_context && Object.keys(reportData.rag_context).length > 0 
              ? reportData.rag_context 
              : (reportData?.rag_guidelines || {}));
        
        const numDocs = rag.num_docs || 0;
        const query = rag.query || '';
        // Try multiple formats for documents
        const documents = rag.results || rag.documents?.results || rag.documents || [];
        
        // Show section if we have RAG data
        const hasRAGData = numDocs > 0 || query || (documents && documents.length > 0);
        
        return hasRAGData ? (
          <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
            <h2 className="text-xl font-semibold text-white mb-4">Clinical Guidelines (RAG)</h2>
            {numDocs > 0 || (documents && documents.length > 0) ? (
              <div className="space-y-4">
                <p className="text-gray-400 text-sm">
                  Retrieved {numDocs || documents.length} relevant guideline document(s) for this case.
                </p>
                {query ? (
                  <div className="bg-gray-700/50 rounded-lg p-3">
                    <p className="text-xs text-gray-400 mb-1 uppercase">Query:</p>
                    <p className="text-sm text-gray-300 italic">{query}</p>
                  </div>
                ) : null}
                {documents && documents.length > 0 ? (
                  <div className="space-y-3 mt-4">
                    <h3 className="text-sm font-semibold text-gray-300 uppercase">Retrieved Documents:</h3>
                    {documents.slice(0, 3).map((doc, index) => {
                      // Extract source (just filename, not full path)
                      let source = doc.source || doc.filename || '';
                      if (!source) {
                        const metadata = doc.metadata || {};
                        source = metadata.source || metadata.filename || 'Unknown source';
                      }
                      // Clean source to just filename
                      if (source.includes('/') || source.includes('\\')) {
                        source = source.split('/').pop() || source.split('\\').pop() || source;
                      }
                      
                      // Extract content (the actual text)
                      const content = doc.content || doc.text || doc.document || '';
                      const preview = content.length > 300 ? content.substring(0, 300) + '...' : content;
                      
                      // Extract similarity score
                      const similarity = doc.similarity || doc.score || 0;
                      
                      return (
                        <div key={index} className="bg-gray-700/30 rounded-lg p-3 border border-gray-600">
                          <div className="flex items-center justify-between mb-2">
                            <p className="text-sm font-medium text-blue-400">
                              {index + 1}. {source}
                            </p>
                            {similarity > 0 ? (
                              <span className="text-xs text-gray-500">
                                Relevance: {(similarity * 100).toFixed(1)}%
                              </span>
                            ) : null}
                          </div>
                          {preview ? (
                            <p className="text-xs text-gray-400 italic leading-relaxed mt-2">{preview}</p>
                          ) : (
                            <p className="text-xs text-gray-500 italic">No content preview available</p>
                          )}
                        </div>
                      );
                    })}
                  </div>
                ) : null}
              </div>
            ) : (
              <p className="text-gray-400 italic">No specific guidelines retrieved. Using general radiology best practices.</p>
            )}
          </div>
        ) : null;
      })()}

      {/* Chat Widget */}
      <ChatWidget reportId={reportId} reportData={reportData} />
    </div>
  );
};

export default Analysis;

