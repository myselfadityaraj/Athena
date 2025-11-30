import React, { useState } from 'react';
import VideoUpload from './components/VideoUpload';
import SwingAnalysis from './components/SwingAnalysis';
import ProgressDashboard from './components/ProgressDashboard';
import './App.css';

const App = () => {
  const [currentView, setCurrentView] = useState('upload');
  const [analysisResult, setAnalysisResult] = useState(null);
  const [annotatedVideoUrl, setAnnotatedVideoUrl] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [userId, setUserId] = useState(() => {
    let id = localStorage.getItem('user_id');
    if (!id) {
      id = `user_${Date.now()}`;
      localStorage.setItem('user_id', id);
    }
    return id;
  });

  const handleUpload = async (formData) => {
    setIsLoading(true);
    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Analysis failed');
      }

      const data = await response.json();
      setAnalysisResult(data);
      setAnnotatedVideoUrl(data.annotated_video_url);
      setCurrentView('results');
    } catch (error) {
      alert(`Error: ${error.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <h1>⛳ SmartSwing</h1>
          <p>Golf Swing Analysis & Improvement</p>
        </div>
        <nav className="navigation">
          <button
            className={`nav-button ${currentView === 'upload' ? 'active' : ''}`}
            onClick={() => setCurrentView('upload')}
          >
            Analyze
          </button>
          <button
            className={`nav-button ${currentView === 'progress' ? 'active' : ''}`}
            onClick={() => setCurrentView('progress')}
          >
            Progress
          </button>
        </nav>
      </header>

      <main className="app-main">
        <div className="container">
          {currentView === 'upload' && (
            <VideoUpload onUpload={handleUpload} isLoading={isLoading} />
          )}

          {currentView === 'results' && (
            <>
              <SwingAnalysis
                analysisResult={analysisResult}
                annotatedVideoUrl={annotatedVideoUrl}
                isLoading={isLoading}
              />
              <button
                className="back-button"
                onClick={() => setCurrentView('upload')}
              >
                ← Analyze Another Swing
              </button>
            </>
          )}

          {currentView === 'progress' && (
            <ProgressDashboard userId={userId} />
          )}
        </div>
      </main>

      <footer className="app-footer">
        <p>&copy; 2024 SmartSwing. Powered by Computer Vision & AI.</p>
      </footer>
    </div>
  );
};

export default App;
