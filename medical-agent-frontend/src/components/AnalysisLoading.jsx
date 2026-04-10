import { useEffect, useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';

const AnalysisLoading = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [progress, setProgress] = useState(0);
  const [statusMessage, setStatusMessage] = useState('Initializing analysis...');
  const [reportData, setReportData] = useState(null);
  const [reportId, setReportId] = useState(null);

  const statusMessages = [
    { progress: 0, message: 'Initializing analysis...' },
    { progress: 15, message: 'Loading DICOM file...' },
    { progress: 30, message: 'Running vision AI analysis...' },
    { progress: 50, message: 'Detecting anomalies...' },
    { progress: 65, message: 'Retrieving clinical guidelines...' },
    { progress: 80, message: 'Generating medical report...' },
    { progress: 95, message: 'Finalizing results...' },
    { progress: 100, message: 'Analysis complete!' },
  ];

  useEffect(() => {
    // Get data from navigation state
    if (location.state?.reportData) {
      setReportData(location.state.reportData);
      setReportId(location.state.reportId);
      // If we already have data, navigate immediately
      setTimeout(() => {
        navigate(`/analysis/${location.state.reportId}`, { 
          state: { reportData: location.state.reportData } 
        });
      }, 1000);
      return;
    }

    // Simulate progress if no data
    const interval = setInterval(() => {
      setProgress((prev) => {
        const newProgress = Math.min(prev + 1, 100);
        
        // Update status message based on progress
        const currentStatus = statusMessages.find(
          (status) => newProgress >= status.progress
        );
        if (currentStatus && currentStatus.message !== statusMessage) {
          setStatusMessage(currentStatus.message);
        }

        // If complete, wait a moment then navigate
        if (newProgress >= 100) {
          clearInterval(interval);
          setTimeout(() => {
            // If we have report data, navigate to analysis page
            // Otherwise, go back to new-analysis
            if (reportData && reportId) {
              navigate(`/analysis/${reportId}`, { state: { reportData } });
            } else {
              navigate('/new-analysis');
            }
          }, 1000);
        }

        return newProgress;
      });
    }, 200); // Update every 200ms for smooth animation

    return () => clearInterval(interval);
  }, [location.state, navigate, reportData, reportId, statusMessage]);

  return (
    <div className="min-h-screen bg-gray-900 flex items-center justify-center px-4">
      <div className="max-w-md w-full bg-gray-800 border border-gray-700 rounded-xl shadow-2xl p-8">
        <div className="text-center">
          {/* Logo/Icon */}
          <div className="mb-6">
            <div className="mx-auto w-20 h-20 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center animate-pulse">
              <svg className="w-12 h-12 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>

          {/* Status Message */}
          <h2 className="text-2xl font-bold text-white mb-4">
            Analyzing DICOM
          </h2>
          <p className="text-gray-400 mb-8">{statusMessage}</p>

          {/* Progress Bar */}
          <div className="mb-6">
            <div className="w-full bg-gray-700 rounded-full h-3 overflow-hidden">
              <div
                className="bg-gradient-to-r from-blue-600 to-purple-600 h-3 rounded-full transition-all duration-300 ease-out"
                style={{ width: `${progress}%` }}
              />
            </div>
            <p className="text-sm text-gray-400 mt-2">{progress}%</p>
          </div>

          {/* Loading Animation */}
          <div className="flex justify-center space-x-2 mb-6">
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
            <div className="w-2 h-2 bg-purple-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
          </div>

          {/* Info Text */}
          <p className="text-xs text-gray-500">
            This may take 15-30 seconds depending on file size
          </p>
        </div>
      </div>
    </div>
  );
};

export default AnalysisLoading;

