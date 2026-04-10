import { useState, useEffect } from 'react';

const DicomViewer = ({ imagePath, dicomPath }) => {
  const [imageUrl, setImageUrl] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // If we have a visualization path from backend, use it
    if (imagePath) {
      // Construct full URL
      const fullUrl = imagePath.startsWith('http') 
        ? imagePath 
        : `http://localhost:8000${imagePath.startsWith('/') ? '' : '/'}${imagePath}`;
      
      setImageUrl(fullUrl);
      setLoading(false);
      return;
    }

    // Otherwise, try to load from dicomPath if provided
    if (dicomPath) {
      // For now, we'll show a placeholder
      // In production, you might want to use a DICOM viewer library
      setError('DICOM viewer not fully implemented. Please use visualization from analysis.');
      setLoading(false);
    } else {
      setError('No image available');
      setLoading(false);
    }
  }, [imagePath, dicomPath]);

  if (loading) {
    return (
      <div className="w-full h-64 bg-gray-700 rounded-lg flex items-center justify-center">
        <div className="text-center">
          <svg className="animate-spin h-8 w-8 text-blue-500 mx-auto mb-2" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          <p className="text-sm text-gray-400">Loading image...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="w-full h-64 bg-gray-700 rounded-lg flex items-center justify-center">
        <div className="text-center text-gray-400">
          <svg className="h-12 w-12 mx-auto mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          <p className="text-sm">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full">
      <div className="relative bg-gray-700 rounded-lg overflow-hidden border border-gray-600">
        <img
          src={imageUrl}
          alt="DICOM Analysis"
          className="w-full h-auto"
          onError={() => {
            setError('Failed to load image');
            setImageUrl(null);
          }}
        />
      </div>
      {imageUrl && (
        <div className="mt-2 text-center">
          <a
            href={imageUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="text-sm text-blue-400 hover:text-blue-300 transition-colors"
          >
            View full size
          </a>
        </div>
      )}
    </div>
  );
};

export default DicomViewer;

