import React, { useState, useEffect } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { booksAPI } from '../api';
import { useToast } from '../context/ToastContext';
import { useAuth } from '../context/AuthContext';

const STATUS_ICONS = {
  completed: '✓',
  processing: '⟳',
  failed: '✕',
  uploaded: '◔'
};

const COVER_GRADIENTS = [
  'linear-gradient(135deg, #7c3aed, #f43f5e)',
  'linear-gradient(135deg, #06b6d4, #8b5cf6)',
  'linear-gradient(135deg, #f59e0b, #ef4444)',
  'linear-gradient(135deg, #10b981, #3b82f6)',
  'linear-gradient(135deg, #ec4899, #8b5cf6)',
  'linear-gradient(135deg, #14b8a6, #a855f7)',
  'linear-gradient(135deg, #f97316, #db2777)',
  'linear-gradient(135deg, #6366f1, #06b6d4)',
];

function getBookGradient(title) {
  let hash = 0;
  for (let i = 0; i < title.length; i++) {
    hash = title.charCodeAt(i) + ((hash << 5) - hash);
  }
  return COVER_GRADIENTS[Math.abs(hash) % COVER_GRADIENTS.length];
}

export default function Dashboard() {
  const [books, setBooks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const toast = useToast();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [searchParams] = useSearchParams();
  const searchQuery = (searchParams.get('q') || '').toLowerCase();

  useEffect(() => {
    loadBooks();
    const interval = setInterval(loadBooks, 5000);
    return () => clearInterval(interval);
  }, []);

  async function loadBooks() {
    try {
      const data = await booksAPI.getAll();
      setBooks(data.books);
    } catch (err) {
      toast.error('Failed to load books');
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(e, bookId) {
    e.stopPropagation();
    if (!window.confirm('Are you sure you want to delete this book?')) return;
    try {
      await booksAPI.delete(bookId);
      setBooks(books.filter(b => b.id !== bookId));
      toast.success('Book deleted');
    } catch (err) {
      toast.error('Failed to delete book');
    }
  }

  function formatDate(iso) {
    return new Date(iso).toLocaleDateString('en-US', {
      month: 'short', day: 'numeric', year: 'numeric'
    });
  }

  const filteredBooks = books.filter(b => {
    // 1. Status Filter
    if (filter !== 'all' && b.status !== filter) return false;
    
    // 2. Search Filter
    if (searchQuery && !b.title.toLowerCase().includes(searchQuery)) return false;
    
    return true;
  });

  if (loading) {
    return <div className="spinner-container"><div className="spinner" /></div>;
  }

  return (
    <div className="fade-up">
      {/* Header */}
      <div className="library-header">
        <div>
          <h1>Welcome back{user ? `, ${user.username}` : ''} 👋</h1>
          <p>{books.length} {books.length === 1 ? 'book' : 'books'} in your library</p>
        </div>
        <Link to="/upload">
          <button className="btn btn-primary" id="dashboard-upload-btn">
            ✦ Generate New Book
          </button>
        </Link>
      </div>

      {/* Filters */}
      {books.length > 0 && (
        <div className="library-filters">
          {['all', 'completed', 'processing', 'failed'].map(f => (
            <button
              key={f}
              className={`filter-btn ${filter === f ? 'active' : ''}`}
              onClick={() => setFilter(f)}
            >
              {f === 'all' ? 'All' : f.charAt(0).toUpperCase() + f.slice(1)}
            </button>
          ))}
        </div>
      )}

      {/* Content */}
      {filteredBooks.length === 0 && filter === 'all' ? (
        <div className="empty-state">
          <div className="empty-icon">📚</div>
          <h3>Your library is empty</h3>
          <p>Upload your first book and transform it into an expressive multi-speaker audiobook.</p>
          <Link to="/upload">
            <button className="btn btn-primary" id="empty-upload-btn">Upload Your First Book</button>
          </Link>
        </div>
      ) : filteredBooks.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon">🔍</div>
          <h3>No {filter} books</h3>
          <p>Try a different filter to find what you're looking for.</p>
        </div>
      ) : (
        <div className="books-grid">
          {filteredBooks.map((book, idx) => (
            <div
              key={book.id}
              className="book-card"
              onClick={() => book.status === 'completed' ? navigate(`/book/${book.id}`) : null}
              style={{ cursor: book.status === 'completed' ? 'pointer' : 'default' }}
              id={`book-card-${book.id}`}
            >
              {/* Cover */}
              <div
                className="book-card-cover"
                style={{ background: getBookGradient(book.title) }}
              >
                <span className="book-cover-letter">{book.title[0].toUpperCase()}</span>
                {book.status === 'completed' && (
                  <div className="play-overlay">
                    <button
                      className="play-overlay-btn"
                      onClick={(e) => { e.stopPropagation(); navigate(`/book/${book.id}`); }}
                    >
                      ▶
                    </button>
                  </div>
                )}
              </div>

              {/* Info */}
              <div className="book-card-title">{book.title}</div>

              <div className="book-card-meta">
                <span className="tag">📄 {book.scene_count} scenes</span>
                <span className="tag">👥 {book.character_count} voices</span>
              </div>

              {book.status === 'processing' && book.processing_step && (
                <div style={{ fontSize: '0.75rem', color: 'var(--accent-cyan)', fontStyle: 'italic', marginBottom: '8px' }}>
                  ⟳ {book.processing_step}
                </div>
              )}

              {book.error_message && (
                <div style={{ fontSize: '0.75rem', color: 'var(--accent-rose)', marginBottom: '8px' }}>
                  {book.error_message}
                </div>
              )}

              {/* Footer */}
              <div className="book-card-footer">
                <span className={`status-badge ${book.status}`}>
                  {STATUS_ICONS[book.status]} {book.status}
                </span>
                <button
                  className="btn-icon-subtle"
                  onClick={(e) => handleDelete(e, book.id)}
                  title="Delete book"
                  id={`delete-btn-${book.id}`}
                >
                  🗑
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
