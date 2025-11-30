import React from 'react';
import './SwingAnalysis.css';

const ScoreGauge = ({ score }) => {
  const getColorClass = (score) => {
    if (score >= 85) return 'excellent';
    if (score >= 70) return 'good';
    if (score >= 55) return 'average';
    if (score >= 40) return 'below-average';
    return 'needs-improvement';
  };

  const getCategory = (score) => {
    if (score >= 85) return 'Excellent';
    if (score >= 70) return 'Good';
    if (score >= 55) return 'Average';
    if (score >= 40) return 'Below Average';
    return 'Needs Improvement';
  };

  return (
    <div className={`score-gauge ${getColorClass(score)}`}>
      <div className="score-display">
        <div className="score-number">{score.toFixed(1)}</div>
        <div className="score-category">{getCategory(score)}</div>
      </div>
    </div>
  );
};

const ComponentScore = ({ name, value }) => {
  const percentage = value;
  return (
    <div className="component-score">
      <div className="component-header">
        <span className="component-name">{name}</span>
        <span className="component-value">{value.toFixed(1)}</span>
      </div>
      <div className="progress-bar">
        <div className="progress-fill" style={{ width: `${percentage}%` }}></div>
      </div>
    </div>
  );
};

const SwingAnalysis = ({ analysisResult, annotatedVideoUrl, isLoading }) => {
  if (isLoading) {
    return (
      <div className="swing-analysis-container">
        <div className="loading-spinner">
          <div className="spinner"></div>
          <p>Analyzing your swing...</p>
        </div>
      </div>
    );
  }

  if (!analysisResult) {
    return null;
  }

  const {
    overall_score,
    component_scores,
    recommendations,
    swing_duration_sec,
    errors
  } = analysisResult;

  return (
    <div className="swing-analysis-container">
      <h2>Analysis Results</h2>

      <div className="results-grid">
        {/* Score Gauge */}
        <div className="score-section">
          <h3>Overall Score</h3>
          <ScoreGauge score={overall_score} />
          <div className="swing-info">
            <p><strong>Swing Duration:</strong> {swing_duration_sec.toFixed(2)}s</p>
          </div>
        </div>

        {/* Component Scores */}
        <div className="components-section">
          <h3>Component Breakdown</h3>
          <div className="components-list">
            <ComponentScore name="Plane Consistency" value={component_scores.plane_consistency} />
            <ComponentScore name="Path Quality" value={component_scores.path_quality} />
            <ComponentScore name="Rotation Separation" value={component_scores.rotation_separation} />
            <ComponentScore name="Rotation Sync" value={component_scores.rotation_sync} />
            <ComponentScore name="Impact Position" value={component_scores.impact_position} />
          </div>
        </div>

        {/* Errors */}
        {errors && errors.length > 0 && (
          <div className="errors-section">
            <h3>Detected Issues</h3>
            <div className="errors-list">
              {errors.map((error, idx) => (
                <div key={idx} className="error-item">
                  <span className="error-icon">⚠️</span>
                  <span>{error}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Recommendations */}
      {recommendations && recommendations.length > 0 && (
        <div className="recommendations-section">
          <h3>Recommendations</h3>
          <ul className="recommendations-list">
            {recommendations.map((rec, idx) => (
              <li key={idx}>{rec}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Annotated Video */}
      {annotatedVideoUrl && (
        <div className="video-section">
          <h3>Annotated Swing Analysis</h3>
          <video
            className="annotated-video"
            controls
            width="100%"
            height="auto"
          >
            <source src={annotatedVideoUrl} type="video/mp4" />
            Your browser does not support the video tag.
          </video>
        </div>
      )}
    </div>
  );
};

export default SwingAnalysis;
