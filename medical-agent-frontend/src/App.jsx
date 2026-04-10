import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { useEffect } from 'react';
import AppLayout from './layout/AppLayout';
import NewAnalysis from './pages/NewAnalysis';
import Analysis from './pages/Analysis';
import ReportsHistory from './pages/ReportsHistory';
import AnalysisLoading from './components/AnalysisLoading';

// Component to track route changes
function RouteTracker() {
  const location = useLocation();
  
  useEffect(() => {
    console.log('🛤️ Route changed:', window.location.pathname);
    console.log('📍 Location object:', {
      pathname: location.pathname,
      search: location.search,
      hash: location.hash,
      state: location.state ? 'HAS STATE' : 'NO STATE'
    });
  }, [location]);
  
  return null;
}

function App() {
  useEffect(() => {
    console.log('🚀 App component mounted');
    console.log('🛤️ Initial route:', window.location.pathname);
  }, []);

  return (
    <Router>
      <RouteTracker />
      <Routes>
        {/* Redirect root to new-analysis */}
        <Route path="/" element={<Navigate to="/new-analysis" replace />} />
        
        {/* Routes with AppLayout */}
        <Route
          path="/new-analysis"
          element={
            <AppLayout>
              <NewAnalysis />
            </AppLayout>
          }
        />
        <Route
          path="/history"
          element={
            <AppLayout>
              <ReportsHistory />
            </AppLayout>
          }
        />
        <Route
          path="/analysis/:reportId"
          element={
            <AppLayout>
              <Analysis />
            </AppLayout>
          }
        />
        
        {/* Loading page (standalone, no layout) */}
        <Route path="/loading" element={<AnalysisLoading />} />
      </Routes>
    </Router>
  );
}

export default App;

