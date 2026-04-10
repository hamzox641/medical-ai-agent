import { useEffect, useState } from 'react';
import { useParams, useLocation, useNavigate } from 'react-router-dom';
import DicomViewer from '../components/DicomViewer';
import ChatWidget from '../components/ChatWidget';

const Analysis = () => {
  const { reportId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const [reportData, setReportData] = useState(location.state?.reportData || null);
  const [loading, setLoading] = useState(!reportData);

  // Debug logging
  useEffect(() => {
    console.log('=== Analysis Component Debug ===');
    console.log('reportId:', reportId);
    console.log('location.state:', location.state);
    console.log('reportData:', reportData);
    console.log('reportData?.results:', reportData?.results);
  }, [reportId, location.state, reportData]);

  useEffect(() => {
    // If no data in location state, try to load from localStorage or fetch
    if (!reportData) {
      const stored = localStorage.getItem(`report_${reportId}`);
      if (stored) {
        try {
          const parsed = JSON.parse(stored);
          console.log('Loaded from localStorage:', parsed);
          setReportData(parsed);
          setLoading(false);
        } catch (e) {
          console.error('Error parsing localStorage data:', e);
          setLoading(false);
        }
      } else {
        console.warn('No report data found in location state or localStorage');
        // Could fetch from API here if needed
        setLoading(false);
      }
    } else {
      console.log('Saving reportData to localStorage');
      localStorage.setItem(`report_${reportId}`, JSON.stringify(reportData));
    }
  }, [reportId, reportData]);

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

  // Nouvelle structure : results contient vision_analysis, rag_context, medical_report, etc.
  const results = reportData?.results || {};
  const visionAnalysis = results.vision_analysis || {};
  const classification = visionAnalysis.classification || results.classification || {};
  const segmentation = visionAnalysis.segmentation || results.segmentation || {};
  const risk = visionAnalysis.risk || {};
  const riskScore = risk.score || visionAnalysis.risk_score || results.risk_score || 0;
  // Utiliser risk_level du backend si disponible (plus fiable que recalculer)
  const riskLevelFromBackend = risk.level || risk.risk_level || visionAnalysis.risk_level;
  // Medical report peut être dans results.medical_report ou directement dans reportData
  const medicalReport = results.medical_report || reportData?.medical_report || '';
  const recommendations = results.recommendations || [];
  const urgency = results.urgency || 'UNKNOWN';
  const visualizationPath = reportData?.visualization_url || visionAnalysis.visualization_path || results.visualization_path;
  
  // Debug: vérifier si medical_report existe
  console.log('=== Data Extraction Debug ===');
  console.log('Full reportData:', reportData);
  console.log('Full results:', results);
  console.log('visionAnalysis:', visionAnalysis);
  console.log('classification:', classification);
  console.log('segmentation:', segmentation);
  console.log('risk:', risk);
  console.log('riskScore:', riskScore);
  console.log('riskLevelFromBackend:', riskLevelFromBackend);
  console.log('Medical report check:', {
    'results.medical_report': !!results.medical_report,
    'reportData.medical_report': !!reportData?.medical_report,
    'medicalReport length': medicalReport.length,
    'medicalReport preview': medicalReport ? medicalReport.substring(0, 100) : 'EMPTY'
  });
  console.log('recommendations:', recommendations);
  console.log('urgency:', urgency);
  console.log('visualizationPath:', visualizationPath);
  console.log('topPathology:', topPathology);
  console.log('top5:', top5);

  // Debug: Log extracted data
  console.log('Extracted data:', {
    hasResults: !!results,
    hasVisionAnalysis: !!visionAnalysis,
    classification,
    segmentation,
    riskScore,
    hasMedicalReport: !!medicalReport,
    recommendationsCount: recommendations.length,
    urgency,
    visualizationPath
  });

  // Determine risk level
  // Note: risk score is on a scale of 0-7, convert to percentage for display
  const riskScorePercent = (riskScore / 7) * 100;
  const getRiskLevel = (score, backendLevel = null) => {
    // Si on a le level du backend, l'utiliser (plus fiable)
    if (backendLevel) {
      if (backendLevel === 'HIGH' || backendLevel === 'URGENT') {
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
      } else if (backendLevel === 'MODERATE' || backendLevel === 'ROUTINE') {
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
    }
    
    // Sinon, calculer depuis le score (0-7)
    if (score >= 5) return { 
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
    if (score >= 3) return { 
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
  };

  const riskInfo = getRiskLevel(riskScore, riskLevelFromBackend);

  // Get top pathology
  const topPathology = classification.top_pathology || classification.top_prediction || 'N/A';
  const topConfidence = classification.top_confidence || 0;
  const top5 = classification.top5 || classification.top5_predictions || classification.predictions || [];

  // Ensure we always show something, even if data is missing
  const hasData = !!(results && Object.keys(results).length > 0);

  // Vérifier qu'on a au moins quelques données avant de rendre
  const hasAnyData = !!(results && Object.keys(results).length > 0) || 
                     !!(visionAnalysis && Object.keys(visionAnalysis).length > 0) ||
                     !!(classification && Object.keys(classification).length > 0) ||
                     !!medicalReport ||
                     !!visualizationPath;
  
  console.log('=== Render Check ===');
  console.log('hasAnyData:', hasAnyData);
  console.log('reportData exists:', !!reportData);
  console.log('results exists:', !!results);
  console.log('visionAnalysis exists:', !!visionAnalysis);
  console.log('Will render content:', hasAnyData);
  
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
            <DicomViewer imagePath={visualizationPath} />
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
              <p className="text-xs text-gray-500 mt-1">Level: {risk.level || riskInfo.level}</p>
            </div>
          </div>

          {/* Classification Card */}
          <div className="bg-gray-800 rounded-xl border border-gray-700 p-6 transition-all duration-300 hover:shadow-lg hover:shadow-blue-500/10">
            <h2 className="text-xl font-semibold text-white mb-4">Classification</h2>
            <div className="space-y-3">
              <div className="bg-gray-700/50 rounded-lg p-4">
                <p className="text-sm text-gray-400 mb-1">Top Pathology</p>
                <p className="text-lg font-semibold text-white">{topPathology}</p>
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
              ) : (
                <p className="text-gray-500 text-sm italic">No classification predictions available</p>
              )}
            </div>
          </div>

          {/* Segmentation Card */}
          <div className="bg-gray-800 rounded-xl border border-gray-700 p-6 transition-all duration-300 hover:shadow-lg hover:shadow-purple-500/10">
            <h2 className="text-xl font-semibold text-white mb-4">Segmentation</h2>
            <div className="space-y-3">
              {segmentation.num_nodules !== undefined ? (
                <div className="bg-gray-700/50 rounded-lg p-4">
                  <p className="text-sm text-gray-400 mb-1">Detected Nodules</p>
                  <p className="text-2xl font-bold text-white">{segmentation.num_nodules}</p>
                </div>
              ) : (
                <p className="text-gray-500 text-sm italic">No segmentation data available</p>
              )}
              {segmentation.nodule_percentage !== undefined ? (
                <div className="bg-gray-700/50 rounded-lg p-4">
                  <p className="text-sm text-gray-400 mb-1">Affected Area</p>
                  <p className="text-2xl font-bold text-white">{segmentation.nodule_percentage.toFixed(1)}%</p>
                </div>
              ) : null}
            </div>
          </div>
        </div>
      </div>

      {/* Medical Report Section */}
      <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-white">Medical Report</h2>
          {urgency && (
            <span className={`px-3 py-1 rounded-full text-sm font-bold ${
              urgency === 'URGENT' ? 'bg-red-500/20 text-red-400 border border-red-500/50' :
              urgency === 'ROUTINE' ? 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/50' :
              'bg-green-500/20 text-green-400 border border-green-500/50'
            }`}>
              {urgency}
            </span>
          )}
        </div>
        <div className="space-y-4">
          {medicalReport ? (
            <div className="bg-gray-700/30 rounded-lg p-4">
              <p className="text-gray-300 whitespace-pre-wrap leading-relaxed">{medicalReport}</p>
            </div>
          ) : (
            <p className="text-gray-400 italic">No detailed report available. Analysis data is displayed above.</p>
          )}
          
          {recommendations && recommendations.length > 0 && (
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
          )}
        </div>
      </div>

      {/* Guidelines Section (RAG) */}
      {results.rag_context && (
        <div className="bg-gray-800 rounded-xl border border-gray-700 p-6">
          <h2 className="text-xl font-semibold text-white mb-4">Clinical Guidelines (RAG)</h2>
          {results.rag_context.num_docs > 0 ? (
            <div className="space-y-2">
              <p className="text-gray-400 text-sm">
                Retrieved {results.rag_context.num_docs} relevant guideline document(s) for this case.
              </p>
              {results.rag_context.query && (
                <p className="text-gray-500 text-xs italic">Query: {results.rag_context.query}</p>
              )}
            </div>
          ) : (
            <p className="text-gray-400 italic">No specific guidelines retrieved. Using general radiology best practices.</p>
          )}
        </div>
      )}

      {/* Chat Widget */}
      <ChatWidget reportId={reportId} reportData={reportData} />
    </div>
  );
};

export default Analysis;

