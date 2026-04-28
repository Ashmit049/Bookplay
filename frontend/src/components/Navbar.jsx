import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  async function handleLogout() {
    await logout();
    navigate('/login');
  }

  const isDashboard = location.pathname === '/dashboard';

  return (
    <nav className="navbar">
      <Link to="/dashboard" className="navbar-brand" style={{ textDecoration: 'none' }}>
        <div className="logo-icon">📖</div>
        <span>BookPlay</span>
      </Link>

      <div className="navbar-actions">
        {!isDashboard ? (
          <Link to="/dashboard">
            <button className="btn btn-secondary" id="nav-library-btn" style={{ padding: '8px 20px', fontSize: '0.85rem' }}>
              📚 My Library
            </button>
          </Link>
        ) : (
          <Link to="/upload">
            <button className="btn btn-primary" id="nav-upload-btn" style={{ padding: '8px 20px', fontSize: '0.85rem' }}>
              ✦ Upload Book
            </button>
          </Link>
        )}

        {user && (
          <div className="navbar-user">
            <div className="avatar">{user.username[0].toUpperCase()}</div>
            <span>{user.username}</span>
          </div>
        )}

        <button className="btn btn-icon" onClick={handleLogout} title="Log out" id="nav-logout-btn">
          ⏻
        </button>
      </div>
    </nav>
  );
}
