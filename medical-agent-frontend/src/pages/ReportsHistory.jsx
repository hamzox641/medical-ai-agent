import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getReportsList } from '../services/api';

const ReportsHistory = () => {
  const navigate = useNavigate();
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all'); // all, high, medium, low

  useEffect(() => {
    // Load reports from API
    const loadReports = async () => {
      setLoading(true);
      try {
        console.log('📡 Fetching reports list from API...');
        const response = await getReportsList();
        
        if (response.success && response.reports) {
          console.log(`✅ Loaded ${response.reports.length} reports from database`);
          
          // Map urgency from backend (NON-URGENT/MODERATE/URGENT) to display format (LOW/MEDIUM/HIGH)
          const urgencyToDisplayMap = {
            'URGENT': 'HIGH',
            'MODERATE': 'MEDIUM',
            'ROUTINE': 'MEDIUM',
            'NON-URGENT': 'LOW',
            'HIGH': 'HIGH',
            'MEDIUM': 'MEDIUM',
            'LOW': 'LOW'
          };
          
          const formattedReports = response.reports.map((report) => {
            // Use urgency from DB (NON-URGENT/MODERATE/URGENT) and map to display format
            const urgencyFromDB = report.urgency || report.status || 'UNKNOWN';
            const displayStatus = urgencyToDisplayMap[urgencyFromDB] || getRiskLevel(report.risk_score || 0).level;
            
            console.log(`[REPORTS HISTORY] Report ${report.id}: score=${report.risk_score}/7, urgency=${urgencyFromDB}, display=${displayStatus}`);
            
            return {
              id: report.id,
              date: new Date(report.date).toLocaleDateString(),
              timestamp: new Date(report.date).getTime(),
              studyId: report.study_id,
              topPathology: report.top_pathology || 'N/A',
              riskScore: report.risk_score || 0,
              status: displayStatus,  // Use mapped urgency from DB
              urgency: urgencyFromDB,  // Keep original urgency for reference
            };
          });
          
          setReports(formattedReports);
        } else {
          console.warn('⚠️ No reports found in API response');
          setReports([]);
        }
      } catch (error) {
        console.error('❌ Error loading reports from API:', error);
        setReports([]);
      } finally {
        setLoading(false);
      }
    };

    loadReports();
  }, []);

  const getRiskLevel = (score) => {
    // Risk score is on scale 0-7, not 0-100
    if (score >= 6) return { level: 'HIGH', color: 'red', gradientFrom: 'from-red-500', gradientTo: 'to-red-600' };
    if (score >= 3) return { level: 'MEDIUM', color: 'yellow', gradientFrom: 'from-yellow-500', gradientTo: 'to-yellow-600' };
    return { level: 'LOW', color: 'green', gradientFrom: 'from-green-500', gradientTo: 'to-green-600' };
  };

  const filteredReports = reports.filter(report => {
    if (filter === 'all') return true;
    return report.status.toLowerCase() === filter.toLowerCase();
  });

  const getStatusBadge = (status) => {
    const riskInfo = getRiskLevel(
      reports.find(r => r.status === status)?.riskScore || 0
    );
    const colorMap = {
      HIGH: 'bg-red-900/30 text-red-400 border-red-500/50',
      MEDIUM: 'bg-yellow-900/30 text-yellow-400 border-yellow-500/50',
      LOW: 'bg-green-900/30 text-green-400 border-green-500/50',
    };
    return colorMap[status] || 'bg-gray-700 text-gray-400 border-gray-600';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center">
          <svg className="animate-spin h-12 w-12 text-blue-500 mx-auto mb-4" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          <p className="text-gray-400">Loading reports...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Reports History</h1>
          <p className="text-gray-400">View and manage your previous analyses</p>
        </div>
        <button
          onClick={() => navigate('/new-analysis')}
          className="px-4 py-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all duration-200 shadow-lg shadow-blue-500/30 hover:shadow-blue-500/50"
        >
          New Analysis
        </button>
      </div>

      {/* Filters */}
      <div className="flex space-x-2">
        {['all', 'high', 'medium', 'low'].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-4 py-2 rounded-lg font-medium transition-all ${
              filter === f
                ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white'
                : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
            }`}
          >
            {f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>

      {/* Table */}
      <div className="bg-gray-800 rounded-xl border border-gray-700 overflow-hidden">
        {filteredReports.length === 0 ? (
          <div className="p-12 text-center">
            <svg className="mx-auto h-12 w-12 text-gray-600 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <p className="text-gray-400 mb-2">No reports found</p>
            <p className="text-sm text-gray-500">Create your first analysis to get started</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-700/50 border-b border-gray-700">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Date</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Study ID</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Top Pathology</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Risk Score</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">Status</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-400 uppercase tracking-wider">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-700">
                {filteredReports.map((report) => {
                  const riskInfo = getRiskLevel(report.riskScore);
                  return (
                    <tr
                      key={report.id}
                      className="hover:bg-gray-700/30 transition-colors duration-150 cursor-pointer"
                      onClick={() => navigate(`/analysis/${report.id}`)}
                    >
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{report.date}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-400">{report.studyId ? report.studyId.slice(0, 8) : report.id.slice(0, 8)}...</td>
                      <td className="px-6 py-4 text-sm text-gray-300">{report.topPathology}</td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center">
                          <span className="text-sm font-semibold text-white mr-2">{report.riskScore}/7</span>
                          <div className="w-16 bg-gray-700 rounded-full h-2">
                            <div
                              className={`h-2 bg-gradient-to-r ${riskInfo.gradientFrom} ${riskInfo.gradientTo} rounded-full`}
                              style={{ width: `${(report.riskScore / 7) * 100}%` }}
                            />
                          </div>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-2 py-1 text-xs font-semibold rounded-full border ${getStatusBadge(report.status)}`}>
                          {report.status}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-sm">
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            console.log('🔓 Opening report:', report.id);
                            navigate(`/analysis/${report.id}`, { 
                              state: { 
                                reportId: report.id,
                                fromHistory: true 
                              } 
                            });
                          }}
                          className="text-blue-400 hover:text-blue-300 font-medium transition-colors"
                        >
                          Open
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default ReportsHistory;

