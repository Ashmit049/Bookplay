import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { booksAPI, getAudioUrl } from '../api';
import { useToast } from '../context/ToastContext';

const EMOTION_EMOJI = {
  joy: '😊', sadness: '😢', anger: '😠', fear: '😨',
  surprise: '😮', neutral: '😐'
};

const AVATAR_COLORS = [
  'linear-gradient(135deg, #7c3aed, #a78bfa)',
  'linear-gradient(135deg, #f43f5e, #fb7185)',
  'linear-gradient(135deg, #06b6d4, #67e8f9)',
  'linear-gradient(135deg, #10b981, #6ee7b7)',
  'linear-gradient(135deg, #f59e0b, #fcd34d)',
  'linear-gradient(135deg, #8b5cf6, #c4b5fd)',
  'linear-gradient(135deg, #ec4899, #f9a8d4)',
];

export default function BookPlayer() {
  const { bookId } = useParams();
  const navigate = useNavigate();
  const toast = useToast();
  const audioRef = useRef(null);

  const [book, setBook] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentScene, setCurrentScene] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [progress, setProgress] = useState(0);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [playbackSpeed, setPlaybackSpeed] = useState(1);

  const SPEED_OPTIONS = [0.5, 0.75, 1, 1.25, 1.5, 2];

  useEffect(() => {
    loadBook();
  }, [bookId]);

  async function loadBook() {
    try {
      const data = await booksAPI.getOne(bookId);
      setBook(data.book);
    } catch (err) {
      toast.error('Failed to load book');
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (!book || book.scenes.length === 0) return;
    const scene = book.scenes[currentScene];
    if (!scene?.audio_path || !audioRef.current) return;

    const audio = audioRef.current;
    audio.src = getAudioUrl(scene.audio_path);
    audio.load();

    if (isPlaying) {
      audio.play().catch(() => {});
    }
  }, [currentScene, book]);

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    const onTimeUpdate = () => {
      setCurrentTime(audio.currentTime);
      if (audio.duration) setProgress((audio.currentTime / audio.duration) * 100);
    };
    const onLoaded = () => setDuration(audio.duration || 0);
    const onEnded = () => {
      if (book && currentScene < book.scenes.length - 1) {
        setCurrentScene(prev => prev + 1);
      } else {
        setIsPlaying(false);
      }
    };
    const onPlay = () => setIsPlaying(true);
    const onPause = () => setIsPlaying(false);

    audio.addEventListener('timeupdate', onTimeUpdate);
    audio.addEventListener('loadedmetadata', onLoaded);
    audio.addEventListener('ended', onEnded);
    audio.addEventListener('play', onPlay);
    audio.addEventListener('pause', onPause);

    return () => {
      audio.removeEventListener('timeupdate', onTimeUpdate);
      audio.removeEventListener('loadedmetadata', onLoaded);
      audio.removeEventListener('ended', onEnded);
      audio.removeEventListener('play', onPlay);
      audio.removeEventListener('pause', onPause);
    };
  }, [book, currentScene]);

  function togglePlay() {
    const audio = audioRef.current;
    if (!audio) return;
    if (isPlaying) {
      audio.pause();
    } else {
      audio.play().catch(() => {});
    }
  }

  function cycleSpeed() {
    const currentIdx = SPEED_OPTIONS.indexOf(playbackSpeed);
    const nextIdx = (currentIdx + 1) % SPEED_OPTIONS.length;
    const newSpeed = SPEED_OPTIONS[nextIdx];
    setPlaybackSpeed(newSpeed);
    if (audioRef.current) {
      audioRef.current.playbackRate = newSpeed;
    }
  }

  function handleSceneChange(idx) {
    if (idx < 0 || !book || idx >= book.scenes.length) return;
    setCurrentScene(idx);
    setProgress(0);
    setCurrentTime(0);
  }

  function handleSliderChange(e) {
    const audio = audioRef.current;
    if (!audio || !audio.duration) return;
    const pct = parseFloat(e.target.value);
    audio.currentTime = (pct / 100) * audio.duration;
    setProgress(pct);
    setCurrentTime(audio.currentTime);
  }

  function formatTime(secs) {
    if (!secs || isNaN(secs)) return '0:00';
    const m = Math.floor(secs / 60);
    const s = Math.floor(secs % 60);
    return `${m}:${s.toString().padStart(2, '0')}`;
  }

  async function handleRegenerate() {
    if (!window.confirm('Regenerate audio for this book? This will replace all existing audio.')) return;
    try {
      await booksAPI.regenerate(bookId);
      toast.info('Regeneration started. This may take a few minutes...');
      navigate('/dashboard');
    } catch (err) {
      toast.error(err.message);
    }
  }

  if (loading) {
    return <div className="spinner-container"><div className="spinner" /></div>;
  }
  if (!book) return null;

  const scene = book.scenes[currentScene];

  return (
    <div className="fade-up">
      <audio ref={audioRef} preload="auto" />

      {/* Header */}
      <div className="player-header">
        <div>
          <h1 className="text-gradient">{book.title}</h1>
          <div className="player-header-meta">
            <span className="tag">🎬 {book.scenes.length} scenes</span>
            <span className="tag">👥 {book.characters.length} voices</span>
            {book.original_filename && <span className="tag">📁 {book.original_filename}</span>}
          </div>
        </div>
        <div style={{ display: 'flex', gap: '10px' }}>
          <a
            href={`/api/books/${bookId}/download`}
            className="btn btn-primary"
            id="download-btn"
            style={{ textDecoration: 'none' }}
          >
            ⬇ Download
          </a>
          <button className="btn btn-secondary" onClick={handleRegenerate} id="regenerate-btn">
            🔄 Regenerate
          </button>
          <button className="btn btn-ghost" onClick={() => navigate('/dashboard')} id="back-btn">
            ← Library
          </button>
        </div>
      </div>

      {/* Player Grid */}
      <div className="player-page" style={{ marginTop: '24px' }}>
        {/* Main Area */}
        <div>
          {/* Player Card */}
          <div className="player-card">
            <div className="now-playing-label">Now Playing</div>

            <div className={`player-visualizer ${isPlaying ? 'is-playing' : ''}`}>
              <div className="bar" /><div className="bar" /><div className="bar" />
              <div className="bar" /><div className="bar" /><div className="bar" />
              <div className="bar" />
            </div>

            <div className="player-scene-info">
              <div className="scene-label">Scene {currentScene + 1}</div>
              {scene && (
                <div className="emotion-badge">
                  {EMOTION_EMOJI[scene.emotion] || '😐'} {scene.emotion}
                </div>
              )}
            </div>

            <div className="player-controls">
              <button
                className="btn-skip"
                onClick={() => handleSceneChange(currentScene - 1)}
                disabled={currentScene === 0}
                id="prev-scene-btn"
                title="Previous scene"
              >
                ⏮
              </button>
              <button className="btn-play-main" onClick={togglePlay} id="play-pause-btn">
                {isPlaying ? '⏸' : '▶'}
              </button>
              <button
                className="btn-skip"
                onClick={() => handleSceneChange(currentScene + 1)}
                disabled={currentScene >= book.scenes.length - 1}
                id="next-scene-btn"
                title="Next scene"
              >
                ⏭
              </button>
            </div>

            <div className="player-progress-container" id="audio-progress-container">
              <div className="player-progress-track" />
              <div className="player-progress-fill" style={{ width: `${progress}%` }} />
              <input
                type="range"
                className="player-slider"
                id="audio-progress-bar"
                min="0"
                max="100"
                step="0.1"
                value={progress || 0}
                onChange={handleSliderChange}
              />
            </div>
            <div className="player-time">
              <span>{formatTime(currentTime)}</span>
              <button
                className="speed-btn"
                onClick={cycleSpeed}
                id="speed-control-btn"
                title="Playback speed"
              >
                {playbackSpeed}x
              </button>
              <span>{formatTime(duration)}</span>
            </div>
          </div>

          {/* Scene Text */}
          {scene && (
            <div className="scene-text-panel">
              <h3>Scene {currentScene + 1} — Text</h3>
              <div className="scene-text-content">{scene.text}</div>
            </div>
          )}
        </div>

        {/* Sidebar Panels */}
        <div className="player-sidebar-panel">
          {/* Scenes */}
          <div className="sidebar-panel-card">
            <h3>
              Scenes
              <span style={{ fontWeight: 400, fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                {book.scenes.length}
              </span>
            </h3>
            <div className="scene-list">
              {book.scenes.map((s, i) => (
                <div
                  key={s.id}
                  className={`scene-item ${i === currentScene ? 'active' : ''}`}
                  onClick={() => handleSceneChange(i)}
                  id={`scene-item-${i}`}
                >
                  <div className="scene-num">{i + 1}</div>
                  <div className="scene-item-info">
                    <div className="scene-title">{s.text.substring(0, 50)}...</div>
                    <div className="scene-meta">
                      {EMOTION_EMOJI[s.emotion] || '😐'} {s.emotion}
                      {!s.audio_path && <span style={{ color: 'var(--accent-amber)', marginLeft: '8px' }}>No audio</span>}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Characters */}
          <div className="sidebar-panel-card">
            <h3>
              Characters
              <span style={{ fontWeight: 400, fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                {book.characters.length}
              </span>
            </h3>
            <div className="character-list">
              {book.characters.map((char, i) => (
                <div key={char.id} className="character-item" id={`char-${char.id}`}>
                  <div
                    className="character-avatar"
                    style={{ background: AVATAR_COLORS[i % AVATAR_COLORS.length] }}
                  >
                    {char.name[0].toUpperCase()}
                  </div>
                  <div>
                    <div className="char-name">{char.name}</div>
                    <div className="char-voice">{char.voice_name || 'Not assigned'}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
