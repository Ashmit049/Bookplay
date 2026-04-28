import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { statsAPI } from '../api';
import { useToast } from '../context/ToastContext';

const EMOTION_COLORS = {
  joy: '#fbbf24',
  sadness: '#60a5fa',
  anger: '#f87171',
  fear: '#a78bfa',
  surprise: '#34d399',
  neutral: '#94a3b8',
};

const EMOTION_EMOJI = {
  joy: '😊', sadness: '😢', anger: '😠', fear: '😨',
  surprise: '😮', neutral: '😐'
};

const STATUS_CONFIG = {
  completed: { color: '#10b981', icon: '✓', label: 'Completed' },
  processing: { color: '#06b6d4', icon: '⟳', label: 'Processing' },
  failed: { color: '#f43f5e', icon: '✕', label: 'Failed' },
  uploaded: { color: '#f59e0b', icon: '◔', label: 'Uploaded' }
};

function formatDuration(seconds) {
  if (!seconds) return '0m';
  const hours = Math.floor(seconds / 3600);
  const mins = Math.floor((seconds % 3600) / 60);
  if (hours > 0) return `${hours}h ${mins}m`;
  return `${mins}m`;
}

function AnimatedNumber({ value, suffix = '' }) {
  const [display, setDisplay] = useState(0);

  useEffect(() => {
    if (value === 0) { setDisplay(0); return; }
    const duration = 1200;
    const steps = 40;
    const increment = value / steps;
    let current = 0;
    const interval = setInterval(() => {
      current += increment;
      if (current >= value) {
        setDisplay(value);
        clearInterval(interval);
      } else {
        setDisplay(Math.floor(current));
      }
    }, duration / steps);
    return () => clearInterval(interval);
  }, [value]);

  return <span>{display}{suffix}</span>;
}

export default function Stats() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const toast = useToast();
  const navigate = useNavigate();

  useEffect(() => {
    loadStats();
  }, []);

  async function loadStats() {
    try {
      const data = await statsAPI.get();
      setStats(data.stats);
    } catch (err) {
      toast.error('Failed to load statistics');
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return <div className="spinner-container"><div className="spinner" /></div>;
  }

  if (!stats) return null;

  // Compute emotion ring data
  const emotionEntries = Object.entries(stats.emotion_distribution);
  const totalEmotions = emotionEntries.reduce((sum, [, count]) => sum + count, 0);

  // Compute bar chart max
  const maxMonthlyBooks = Math.max(...stats.books_per_month.map(m => m.count), 1);

  return (
    <div className="fade-up">
      <div className="stats-page">
        {/* Header */}
        <div className="stats-header">
          <div>
            <h1>Your <span className="text-gradient">Statistics</span></h1>
            <p>Track your audiobook creation journey</p>
          </div>
        </div>

        {/* Stat Cards */}
        <div className="stat-cards-grid">
          <div className="stat-card" id="stat-books">
            <div className="stat-card-icon" style={{ background: 'rgba(124, 58, 237, 0.15)', color: '#a78bfa' }}>📚</div>
            <div className="stat-card-value"><AnimatedNumber value={stats.total_books} /></div>
            <div className="stat-card-label">Total Books</div>
          </div>
          <div className="stat-card" id="stat-scenes">
            <div className="stat-card-icon" style={{ background: 'rgba(6, 182, 212, 0.15)', color: '#67e8f9' }}>🎬</div>
            <div className="stat-card-value"><AnimatedNumber value={stats.total_scenes} /></div>
            <div className="stat-card-label">Total Scenes</div>
          </div>
          <div className="stat-card" id="stat-characters">
            <div className="stat-card-icon" style={{ background: 'rgba(16, 185, 129, 0.15)', color: '#6ee7b7' }}>👥</div>
            <div className="stat-card-value"><AnimatedNumber value={stats.total_characters} /></div>
            <div className="stat-card-label">Characters Voiced</div>
          </div>
          <div className="stat-card" id="stat-duration">
            <div className="stat-card-icon" style={{ background: 'rgba(244, 63, 94, 0.15)', color: '#fb7185' }}>⏱</div>
            <div className="stat-card-value">{formatDuration(stats.total_duration)}</div>
            <div className="stat-card-label">Audio Generated</div>
          </div>
        </div>

        {/* Charts Row */}
        <div className="stats-charts-grid">
          {/* Books Per Month */}
          <div className="stats-panel">
            <h3>Books Per Month</h3>
            <p className="stats-panel-subtitle">Last 6 months activity</p>
            <div className="bar-chart">
              {stats.books_per_month.map((m, i) => (
                <div className="bar-chart-col" key={i}>
                  <div className="bar-chart-value">{m.count}</div>
                  <div className="bar-chart-bar-container">
                    <div
                      className="bar-chart-bar"
                      style={{
                        height: `${(m.count / maxMonthlyBooks) * 100}%`,
                        animationDelay: `${i * 0.1}s`
                      }}
                    />
                  </div>
                  <div className="bar-chart-label">{m.month}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Emotion Distribution */}
          <div className="stats-panel">
            <h3>Emotion Distribution</h3>
            <p className="stats-panel-subtitle">Across all scenes</p>
            {totalEmotions === 0 ? (
              <div className="stats-empty-mini">No scene data yet</div>
            ) : (
              <div className="emotion-stats">
                {emotionEntries
                  .sort((a, b) => b[1] - a[1])
                  .map(([emotion, count]) => {
                    const pct = Math.round((count / totalEmotions) * 100);
                    return (
                      <div key={emotion} className="emotion-stat-row">
                        <div className="emotion-stat-label">
                          <span className="emotion-stat-emoji">{EMOTION_EMOJI[emotion] || '😐'}</span>
                          <span>{emotion}</span>
                        </div>
                        <div className="emotion-stat-bar-track">
                          <div
                            className="emotion-stat-bar-fill"
                            style={{
                              width: `${pct}%`,
                              background: EMOTION_COLORS[emotion] || '#94a3b8'
                            }}
                          />
                        </div>
                        <div className="emotion-stat-pct">{pct}%</div>
                      </div>
                    );
                  })}
              </div>
            )}
          </div>
        </div>

        {/* Bottom Row */}
        <div className="stats-charts-grid">
          {/* Status Breakdown */}
          <div className="stats-panel">
            <h3>Book Status</h3>
            <p className="stats-panel-subtitle">Processing overview</p>
            <div className="status-breakdown">
              {Object.entries(STATUS_CONFIG).map(([status, config]) => {
                const count = status === 'completed' ? stats.completed_books
                  : status === 'processing' ? stats.processing_books
                  : status === 'failed' ? stats.failed_books
                  : stats.total_books - stats.completed_books - stats.processing_books - stats.failed_books;
                if (count === 0 && status === 'uploaded') return null;
                return (
                  <div key={status} className="status-breakdown-item">
                    <div
                      className="status-breakdown-dot"
                      style={{ background: config.color }}
                    />
                    <span className="status-breakdown-label">{config.label}</span>
                    <span className="status-breakdown-count">{count}</span>
                    {stats.total_books > 0 && (
                      <div className="status-breakdown-bar-track">
                        <div
                          className="status-breakdown-bar-fill"
                          style={{
                            width: `${(count / stats.total_books) * 100}%`,
                            background: config.color
                          }}
                        />
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* Recent Activity */}
          <div className="stats-panel">
            <h3>Recent Activity</h3>
            <p className="stats-panel-subtitle">Latest uploads</p>
            {stats.recent_books.length === 0 ? (
              <div className="stats-empty-mini">No books yet</div>
            ) : (
              <div className="activity-feed">
                {stats.recent_books.map((book) => (
                  <div
                    key={book.id}
                    className="activity-item"
                    onClick={() => book.status === 'completed' ? navigate(`/book/${book.id}`) : null}
                    style={{ cursor: book.status === 'completed' ? 'pointer' : 'default' }}
                  >
                    <div className="activity-icon">
                      {book.status === 'completed' ? '✓' : book.status === 'processing' ? '⟳' : '✕'}
                    </div>
                    <div className="activity-info">
                      <div className="activity-title">{book.title}</div>
                      <div className="activity-meta">
                        {new Date(book.upload_date).toLocaleDateString('en-US', {
                          month: 'short', day: 'numeric'
                        })}
                        {' · '}
                        {book.scene_count} scenes
                        {' · '}
                        {book.character_count} voices
                      </div>
                    </div>
                    <span className={`status-badge ${book.status}`}>
                      {book.status}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
