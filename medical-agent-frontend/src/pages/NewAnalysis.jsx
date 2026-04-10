import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { analyzeDicom } from '../services/api';

const NewAnalysis = () => {
  const navigate = useNavigate();
  const [dicomFile, setDicomFile] = useState(null);
  const [patientAge, setPatientAge] = useState('');
  const [symptoms, setSymptoms] = useState('');
  const [medicalHistory, setMedicalHistory] = useState('');
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState(null);
  const [preview, setPreview] = useState(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    handleFileSelect(file);
  };

  const handleFileSelect = (file) => {
    if (!file) return;

    const validExtensions = ['.dcm', '.dicom'];
    const fileExtension = file.name.toLowerCase().substring(file.name.lastIndexOf('.'));
    
    if (!validExtensions.includes(fileExtension)) {
      setError('Please upload a valid DICOM file (.dcm or .dicom)');
      return;
    }

    setDicomFile(file);
    setError(null);

    const reader = new FileReader();
    reader.onload = () => {
      setPreview({
        name: file.name,
        size: (file.size / 1024 / 1024).toFixed(2) + ' MB',
        type: file.type || 'application/dicom'
      });
    };
    reader.readAsDataURL(file);
  };

  const handleFileInput = (e) => {
    const file = e.target.files[0];
    handleFileSelect(file);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!dicomFile) {
      setError('Please select a DICOM file');
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      const patientContext = {
        age: patientAge,
        symptoms: symptoms,
        history: medicalHistory,
      };

      console.log('📤 Sending DICOM upload request...');
      console.log('📁 File:', dicomFile.name, `(${(dicomFile.size / 1024 / 1024).toFixed(2)} MB)`);
      console.log('👤 Patient context:', patientContext);

      const result = await analyzeDicom(dicomFile, patientContext);
      
      console.log('✅ Upload response received');
      console.log('📦 Full response data:', result);
      console.log('📊 Response structure:', {
        hasSuccess: !!result.success,
        hasReportId: !!result.report_id,
        hasResults: !!result.results,
        resultsKeys: result.results ? Object.keys(result.results) : [],
        hasMedicalReport: !!result.medical_report,
        hasVisualizationUrl: !!result.visualization_url
      });
      console.log('🔍 Detailed results:', result.results);
      console.log('🆔 Report ID:', result.id || result.report_id);
      
      // Extract report ID (prefer id, then report_id, then generate one)
      const reportId = result.id || result.report_id || Date.now().toString();
      const navigationPath = `/analysis/${reportId}`;
      
      // Extract all data including segmentation and RAG context
      const visionAnalysis = result.results?.vision_analysis || {};
      const segmentation = result.segmentation || visionAnalysis.segmentation || {};
      const ragContext = result.rag_context || result.rag_guidelines || result.results?.rag_context || {};
      
      // Ensure all data is at top level for frontend compatibility
      const reportDataForNavigation = {
        ...result,
        // Medical report and basic fields
        medical_report: result.medical_report || result.results?.medical_report || '',
        top_pathology: result.top_pathology || visionAnalysis.classification?.top_pathology || '',
        risk_score: result.risk_score || visionAnalysis.risk_score || 0,
        urgency: result.urgency || result.results?.urgency || 'UNKNOWN',
        visualization_url: result.visualization_url || visionAnalysis.visualization_path || '',
        recommendations: result.recommendations || result.results?.recommendations || [],
        // Segmentation data
        segmentation: result.segmentation || segmentation,
        segmentation_data: result.segmentation_data || segmentation,
        num_nodules: result.num_nodules || segmentation.num_nodules || 0,
        nodule_percentage: result.nodule_percentage || segmentation.nodule_percentage || 0,
        // RAG context
        rag_context: ragContext,
        rag_guidelines: ragContext
      };
      
      console.log('📊 Report data for navigation:', {
        hasSegmentation: !!reportDataForNavigation.segmentation,
        num_nodules: reportDataForNavigation.num_nodules,
        nodule_percentage: reportDataForNavigation.nodule_percentage,
        hasRAGContext: !!reportDataForNavigation.rag_context,
        rag_num_docs: reportDataForNavigation.rag_context?.num_docs,
        rag_keys: reportDataForNavigation.rag_context ? Object.keys(reportDataForNavigation.rag_context) : []
      });
      
      console.log('🔄 Navigating to:', navigationPath);
      console.log('📋 Navigation state:', {
        reportData: reportDataForNavigation,
        reportId: reportId,
        hasReportData: !!reportDataForNavigation,
        hasMedicalReport: !!reportDataForNavigation.medical_report,
        medicalReportLength: reportDataForNavigation.medical_report?.length || 0
      });
      
      navigate(navigationPath, { 
        state: { 
          reportData: reportDataForNavigation,
          reportId: reportId
        } 
      });
      
      console.log('✅ Navigation triggered');
    } catch (err) {
      console.error('Upload error:', err);
      setError(
        err.response?.data?.error || 
        err.message || 
        'Failed to analyze DICOM file. Please try again.'
      );
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">New Analysis</h1>
        <p className="text-gray-400">Upload a DICOM file for AI-powered medical analysis</p>
      </div>

      {/* Main Card */}
      <div className="bg-gray-800 rounded-xl shadow-xl border border-gray-700 p-6 md:p-8 transition-all duration-300 hover:shadow-2xl hover:shadow-blue-500/10">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* DICOM File Upload */}
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              DICOM File <span className="text-red-400">*</span>
            </label>
            <div
              className={`border-2 border-dashed rounded-lg p-8 text-center transition-all duration-300 ${
                isDragging
                  ? 'border-blue-500 bg-blue-500/10 scale-[1.02]'
                  : 'border-gray-600 hover:border-gray-500 bg-gray-700/50'
              }`}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
            >
              {preview ? (
                <div className="space-y-3 animate-fade-in">
                  <div className="text-green-400">
                    <svg className="mx-auto h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                  <p className="text-sm font-medium text-white">{preview.name}</p>
                  <p className="text-xs text-gray-400">{preview.size}</p>
                  <button
                    type="button"
                    onClick={() => {
                      setDicomFile(null);
                      setPreview(null);
                    }}
                    className="text-sm text-red-400 hover:text-red-300 transition-colors"
                  >
                    Remove file
                  </button>
                </div>
              ) : (
                <div className="space-y-3">
                  <svg className="mx-auto h-12 w-12 text-gray-400" stroke="currentColor" fill="none" viewBox="0 0 48 48">
                    <path d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                  <div className="text-sm text-gray-300">
                    <label htmlFor="dicom-file-input" className="cursor-pointer">
                      <span className="text-blue-400 hover:text-blue-300 font-medium transition-colors">Click to upload</span>
                      <span className="mx-2">or drag and drop</span>
                    </label>
                    <input
                      id="dicom-file-input"
                      type="file"
                      className="hidden"
                      accept=".dcm,.dicom"
                      onChange={handleFileInput}
                    />
                  </div>
                  <p className="text-xs text-gray-500">DICOM files only (.dcm, .dicom)</p>
                </div>
              )}
            </div>
          </div>

          {/* Patient Age */}
          <div>
            <label htmlFor="age" className="block text-sm font-medium text-gray-300 mb-2">
              Patient Age
            </label>
            <input
              type="number"
              id="age"
              min="0"
              max="120"
              value={patientAge}
              onChange={(e) => setPatientAge(e.target.value)}
              className="w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-white placeholder-gray-400 transition-all"
              placeholder="Enter patient age (optional)"
            />
          </div>

          {/* Symptoms */}
          <div>
            <label htmlFor="symptoms" className="block text-sm font-medium text-gray-300 mb-2">
              Symptoms
            </label>
            <textarea
              id="symptoms"
              rows={4}
              value={symptoms}
              onChange={(e) => setSymptoms(e.target.value)}
              className="w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-white placeholder-gray-400 transition-all resize-none"
              placeholder="Describe patient symptoms (optional)"
            />
          </div>

          {/* Medical History */}
          <div>
            <label htmlFor="history" className="block text-sm font-medium text-gray-300 mb-2">
              Medical History
            </label>
            <textarea
              id="history"
              rows={4}
              value={medicalHistory}
              onChange={(e) => setMedicalHistory(e.target.value)}
              className="w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-white placeholder-gray-400 transition-all resize-none"
              placeholder="Relevant medical history (optional)"
            />
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-red-900/50 border border-red-700 text-red-200 px-4 py-3 rounded-lg animate-fade-in">
              <p className="font-medium">Error:</p>
              <p className="text-sm">{error}</p>
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={!dicomFile || isUploading}
            className={`w-full py-3 px-4 rounded-lg font-medium text-white transition-all duration-200 ${
              !dicomFile || isUploading
                ? 'bg-gray-700 cursor-not-allowed opacity-50'
                : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 shadow-lg shadow-blue-500/30 hover:shadow-blue-500/50 hover:scale-[1.02] active:scale-[0.98]'
            }`}
          >
            {isUploading ? (
              <span className="flex items-center justify-center">
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Analyzing...
              </span>
            ) : (
              <span className="flex items-center justify-center">
                <svg className="w-5 h-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
                Run Analysis
              </span>
            )}
          </button>
        </form>
      </div>
    </div>
  );
};

export default NewAnalysis;


