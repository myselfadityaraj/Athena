import React, { useState, useEffect } from 'react';
import './ProgressDashboard.css';

const ProgressDashboard = ({ userId }) => {
  const [history, setHistory] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchProgressData();
  }, [userId]);

  const fetchProgressData = async () => {
    try {
      setLoading(true);
      setError(null);

      // Fetch history
      const historyRes = await fetch(`/api/history/${userId}`);
      if (!historyRes.ok) throw new Error('Failed to fetch history');
      const historyData = await historyRes.json();
      setHistory(historyData.sessions || []);

      // Fetch stats
      const statsRes = await fetch(`/api/stats/${userId}`);
      if (!statsRes.ok) throw new Error('Failed to fetch stats');
      const statsData = await statsRes.json();
      setStats(statsData.stats);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 85) return '#10b981';
    if (score >= 70) return '#3b82f6';
    if (score >= 55) return '#f59e0b';
    if (score >= 40) return '#ef4444';
    return '#7f1d1d';
  };

  if (loading) {
    return <div className="progress-dashboard"><p>Loading...</p></div>;
  }

  if (error) {
    return <div className="progress-dashboard error">{error}</div>;
  }

  return (
    <div className="progress-dashboard">
      <h2>Your Progress</h2>

      {/* Stats Summary */}
      {stats && (
        <div className="stats-summary">
          <div className="stat-card">
            <div className="stat-label">Total Swings Analyzed</div>
            <div className="stat-value">{stats.session_count}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Average Score</div>
            <div className="stat-value">{stats.average_score.toFixed(1)}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Best Score</div>
            <div className="stat-value">{stats.best_score.toFixed(1)}</div>
          </div>
          <div className="stat-card">
            <div className="stat-label">Lowest Score</div>
            <div className="stat-value">{stats.worst_score.toFixed(1)}</div>
          </div>
        </div>
      )}

      {/* History Timeline */}
      <div className="history-section">
        <h3>Recent Analyses</h3>
        {history.length > 0 ? (
          <div className="history-list">
            {history.map((session) => {
              const date = new Date(session.timestamp);
              return (
                <div key={session.session_id} className="history-item">
                  <div className="history-date">
                    {date.toLocaleDateString()} {date.toLocaleTimeString()}
                  </div>
                  <div className="history-score" style={{ color: getScoreColor(session.overall_score) }}>
                    Score: {session.overall_score.toFixed(1)}
                  </div>
                  <div className="history-category">
                    {session.score_category}
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <p className="no-history">No analysis history yet. Upload a swing video to get started!</p>
        )}
      </div>

      {/* Score Distribution Chart */}
      {history.length > 0 && (
        <div className="chart-section">
          <h3>Score Distribution</h3>
          <div className="mini-chart">
            {history.slice(0, 10).map((session, idx) => (
              <div
                key={idx}
                className="chart-bar"
                style={{
                  height: `${(session.overall_score / 100) * 150}px`,
                  backgroundColor: getScoreColor(session.overall_score)
                }}
                title={`Score: ${session.overall_score.toFixed(1)}`}
              ></div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ProgressDashboard;
