import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { booksAPI } from '../api';
import { useToast } from '../context/ToastContext';

const STEPS = [
  { key: 'upload', label: 'Upload' },
  { key: 'analyzing', label: 'Analyzing' },
  { key: 'generating', label: 'Generating' },
];

export default function Upload() {
  const [tab, setTab] = useState('file');
  const [title, setTitle] = useState('');
  const [file, setFile] = useState(null);
  const [text, setText] = useState('');
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [processingStep, setProcessingStep] = useState('');
  const [bookId, setBookId] = useState(null);
  const [currentStepIdx, setCurrentStepIdx] = useState(0);
  const fileInputRef = useRef(null);
  const toast = useToast();
  const navigate = useNavigate();

  // Poll processing status
  useEffect(() => {
    if (!bookId || !processing) return;

    const interval = setInterval(async () => {
      try {
        const data = await booksAPI.getStatus(bookId);
        setProcessingStep(data.processing_step || '');

        // Map processing step to step index
        const step = (data.processing_step || '').toLowerCase();
        if (step.includes('audio') || step.includes('generat')) {
          setCurrentStepIdx(2);
        } else if (step.includes('detect') || step.includes('analyz') || step.includes('assign') || step.includes('split') || step.includes('clean')) {
          setCurrentStepIdx(1);
        } else {
          setCurrentStepIdx(0);
        }

        if (data.status === 'completed') {
          setProcessing(false);
          toast.success('Audiobook generated successfully! 🎉');
          navigate(`/book/${bookId}`);
        } else if (data.status === 'failed') {
          setProcessing(false);
          toast.error(data.error_message || 'Processing failed');
        }
      } catch {
        // ignore polling errors
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [bookId, processing, navigate, toast]);

  function handleDragOver(e) { e.preventDefault(); setDragOver(true); }
  function handleDragLeave() { setDragOver(false); }

  function handleDrop(e) {
    e.preventDefault();
    setDragOver(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) validateAndSetFile(droppedFile);
  }

  function handleFileSelect(e) {
    const selectedFile = e.target.files[0];
    if (selectedFile) validateAndSetFile(selectedFile);
  }

  function validateAndSetFile(f) {
    const ext = f.name.split('.').pop().toLowerCase();
    if (!['pdf', 'txt'].includes(ext)) {
      toast.error('Only PDF and TXT files are allowed');
      return;
    }
    if (f.size > 10 * 1024 * 1024) {
      toast.error('File size must be under 10 MB');
      return;
    }
    setFile(f);
    if (!title) {
      const name = f.name.replace(/\.[^/.]+$/, '').replace(/[_-]/g, ' ');
      setTitle(name.charAt(0).toUpperCase() + name.slice(1));
    }
  }

  async function handleSubmit(e) {
    e.preventDefault();
    if (!title.trim()) { toast.error('Please enter a book title'); return; }
    if (tab === 'file' && !file) { toast.error('Please select a file'); return; }
    if (tab === 'text' && text.trim().length < 50) { toast.error('Text must be at least 50 characters'); return; }

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('title', title.trim());
      if (tab === 'file') {
        formData.append('file', file);
      } else {
        formData.append('text', text);
      }
      const data = await booksAPI.upload(formData);
      setBookId(data.book.id);
      setProcessing(true);
      setUploading(false);
      toast.info('Book uploaded! Processing started...');
    } catch (err) {
      setUploading(false);
      toast.error(err.message);
    }
  }

  // ─── Processing View ───
  if (processing) {
    return (
      <div className="fade-up">
        <div className="processing-card">
          <div style={{ fontSize: '3rem', marginBottom: '16px' }}>⚙️</div>
          <h3>Creating Your Audiobook</h3>
          <p>We're analyzing characters, detecting emotions, and synthesizing voices...</p>

          <div className="progress-track">
            <div className="progress-fill" style={{ width: '100%' }} />
          </div>

          <div className="processing-step">{processingStep}</div>

          <div className="step-indicators">
            {STEPS.map((step, i) => (
              <div className="step-item" key={step.key}>
                <div className={`step-dot ${i < currentStepIdx ? 'done' : i === currentStepIdx ? 'active' : ''}`} />
                <span className={`step-label ${i < currentStepIdx ? 'done' : i === currentStepIdx ? 'active' : ''}`}>
                  {step.label}
                </span>
              </div>
            ))}
          </div>

          <p style={{ marginTop: '24px', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            This may take a few minutes depending on book length.
          </p>
        </div>
      </div>
    );
  }

  // ─── Upload Form View ───
  return (
    <div className="fade-up">
      <div className="upload-container">
        <div className="upload-header">
          <h1 className="text-gradient">Generate Audiobook</h1>
          <p>Upload a PDF or paste text to create your AI audiobook</p>
        </div>

        <form onSubmit={handleSubmit}>
          {/* Title */}
          <div className="input-group" style={{ marginBottom: '24px' }}>
            <label htmlFor="book-title">Book Title</label>
            <input
              id="book-title"
              type="text"
              className="input-field"
              placeholder="Enter the book title..."
              value={title}
              onChange={e => setTitle(e.target.value)}
              required
            />
          </div>

          {/* Tab Selector */}
          <div className="upload-tabs">
            <button
              type="button"
              className={`upload-tab ${tab === 'file' ? 'active' : ''}`}
              onClick={() => setTab('file')}
              id="tab-file"
            >
              📁 Upload File
            </button>
            <button
              type="button"
              className={`upload-tab ${tab === 'text' ? 'active' : ''}`}
              onClick={() => setTab('text')}
              id="tab-text"
            >
              ✏️ Paste Text
            </button>
          </div>

          {/* File Upload */}
          {tab === 'file' && (
            <div
              className={`drop-zone ${dragOver ? 'drag-over' : ''}`}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
              id="drop-zone"
            >
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.txt"
                onChange={handleFileSelect}
              />
              <div className="drop-icon">📄</div>
              <h3>Drag & drop your file here</h3>
              <p>or click to browse — PDF or TXT, max 10 MB</p>
              {file && (
                <div className="selected-file">
                  📎 {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
                </div>
              )}
            </div>
          )}

          {/* Text Input */}
          {tab === 'text' && (
            <div className="input-group" style={{ marginBottom: '24px' }}>
              <label htmlFor="book-text">Book Text</label>
              <textarea
                id="book-text"
                className="input-field"
                placeholder="Paste your book text here... (minimum 50 characters)"
                value={text}
                onChange={e => setText(e.target.value)}
                style={{ minHeight: '250px' }}
              />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textAlign: 'right' }}>
                {text.length} characters
              </span>
            </div>
          )}

          {/* Submit */}
          <button
            type="submit"
            className="btn btn-glow btn-lg"
            disabled={uploading}
            style={{ width: '100%', marginTop: '8px' }}
            id="upload-submit-btn"
          >
            {uploading ? (
              <><div className="spinner sm" /> Uploading...</>
            ) : (
              '🚀 Generate Audiobook'
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
