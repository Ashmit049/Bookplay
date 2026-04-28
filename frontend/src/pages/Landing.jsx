import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Landing() {
  const { user } = useAuth();

  return (
    <div className="landing-page">
      {/* ─── Navigation ─── */}
      <nav className="landing-nav">
        <Link to="/" className="brand">
          <img src="/logo.png" alt="BookPlay" className="logo-img" />
          <span>BookPlay</span>
        </Link>
        <div className="nav-actions">
          {user ? (
            <Link to="/dashboard">
              <button className="btn btn-primary">Go to Dashboard</button>
            </Link>
          ) : (
            <>
              <Link to="/login">
                <button className="btn btn-ghost">Sign In</button>
              </Link>
              <Link to="/signup">
                <button className="btn btn-primary">Get Started</button>
              </Link>
            </>
          )}
        </div>
      </nav>

      {/* ─── Hero ─── */}
      <section className="hero-section">
        <div className="hero-content">
          <div className="hero-badge">✦ AI-Powered Audiobook Engine</div>
          <h1 className="hero-title">
            Turn Books into{' '}
            <span className="text-gradient">Cinematic Audiobooks</span>
          </h1>
          <p className="hero-subtitle">
            Upload any book or paste text, and our AI will detect characters,
            assign unique voices, analyze emotions, and generate immersive
            multi-speaker audio — all in minutes.
          </p>
          <div className="hero-actions">
            <Link to="/signup">
              <button className="btn btn-glow btn-lg" id="hero-cta">
                Generate Audiobook
              </button>
            </Link>
            <Link to="/login">
              <button className="btn btn-secondary btn-lg" id="hero-explore">
                Explore Library
              </button>
            </Link>
          </div>
        </div>
      </section>

      {/* ─── Demo Preview ─── */}
      <section className="demo-section">
        <div className="demo-player-preview fade-up">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
            <div>
              <div style={{ fontSize: '0.7rem', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.1em', color: 'var(--accent-primary-hover)', marginBottom: '4px' }}>Now Playing</div>
              <div style={{ fontSize: '1rem', fontWeight: 700 }}>Chapter 3 — The Departure</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                <span style={{ padding: '2px 8px', background: 'rgba(124,58,237,0.15)', borderRadius: '999px', fontSize: '0.7rem' }}>😢 sadness</span>
                {' '}
                <span style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>Speaker: Emma</span>
              </div>
            </div>
          </div>

          <div className="demo-waveform">
            {Array.from({ length: 30 }, (_, i) => (
              <div key={i} className="bar" style={{ height: `${20 + Math.random() * 60}%` }} />
            ))}
          </div>

          <div className="demo-controls">
            <button className="btn-skip" style={{ background: 'none', border: 'none', color: 'var(--text-secondary)', fontSize: '1rem', cursor: 'pointer' }}>⏮</button>
            <button className="demo-play-btn">▶</button>
            <button className="btn-skip" style={{ background: 'none', border: 'none', color: 'var(--text-secondary)', fontSize: '1rem', cursor: 'pointer' }}>⏭</button>
          </div>

          <div className="demo-meta">
            <span>1:24</span>
            <span>Scene 3 of 12</span>
            <span>4:18</span>
          </div>
        </div>
      </section>

      {/* ─── Features ─── */}
      <section className="features-section">
        <div className="features-header">
          <h2 className="text-gradient">Built for Storytelling</h2>
          <p>Every feature designed to bring your books to life with stunning realism.</p>
        </div>

        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon">👥</div>
            <h3>Multi-Character Voices</h3>
            <p>
              AI detects every character and assigns a unique, fitting voice.
              Male and female characters get correctly gendered voices automatically.
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">🎭</div>
            <h3>Emotion-Aware Narration</h3>
            <p>
              Scenes are analyzed for emotional context — joy, sadness, anger, fear —
              and the voices adapt their tone, pacing, and intensity accordingly.
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">🎬</div>
            <h3>Scene-Based Playback</h3>
            <p>
              Books are intelligently split into scenes with individual playback,
              emotion tagging, and character tracking per segment.
            </p>
          </div>
        </div>
      </section>

      {/* ─── CTA ─── */}
      <section className="cta-section">
        <h2>
          Start creating your{' '}
          <span className="text-gradient">audiobook</span>
        </h2>
        <p>Upload a book, paste text, and let AI do the rest. It's that simple.</p>
        <Link to="/signup">
          <button className="btn btn-glow btn-lg" style={{ position: 'relative', zIndex: 2 }} id="cta-bottom">
            Get Started Free
          </button>
        </Link>
      </section>

      {/* ─── Footer ─── */}
      <footer className="landing-footer">
        <span>© 2026 BookPlay. All rights reserved.</span>
        <span>Built with AI-powered voice synthesis</span>
      </footer>
    </div>
  );
}
