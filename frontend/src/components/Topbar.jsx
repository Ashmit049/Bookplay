import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';

export default function Topbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const [searchValue, setSearchValue] = useState(searchParams.get('q') || '');

  // Keep internal state in sync with URL if it changes from outside
  useEffect(() => {
    setSearchValue(searchParams.get('q') || '');
  }, [searchParams]);

  function handleSearchChange(e) {
    const val = e.target.value;
    setSearchValue(val);
    
    if (location.pathname !== '/dashboard' && val.trim().length > 0) {
      // If we are not on the dashboard and typing, optionally you can wait for 'Enter'
      // but let's navigate them immediately so they see the filtering.
      navigate(`/dashboard?q=${encodeURIComponent(val)}`);
    } else if (location.pathname === '/dashboard') {
      // Update URL search params directly without a full reload
      if (val) {
        setSearchParams({ q: val });
      } else {
        setSearchParams({});
      }
    }
  }

  async function handleLogout() {
    await logout();
    navigate('/');
  }

  // Generate dynamic title based on route
  const getPageTitle = () => {
    if (location.pathname === '/dashboard') return 'My Library';
    if (location.pathname === '/upload') return 'Generate Audiobook';
    if (location.pathname.startsWith('/book/')) return 'Audio Player';
    if (location.pathname === '/stats') return 'Statistics';
    if (location.pathname === '/profile') return 'Settings';
    return 'Dashboard';
  };

  return (
    <header className="topbar">
      <div className="topbar-left">
        <h2>{getPageTitle()}</h2>
      </div>

      <div className="topbar-right">
        <div className="search-bar">
          <span className="icon">🔍</span>
          <input 
            type="text" 
            placeholder="Search library..." 
            value={searchValue}
            onChange={handleSearchChange}
          />
        </div>

        {user && (
          <div
            className="user-profile"
            onClick={() => navigate('/profile')}
            style={{ cursor: 'pointer' }}
            title="Profile & Settings"
          >
            <div className="avatar">{user.username[0].toUpperCase()}</div>
            <div className="user-info">
              <span className="user-name">{user.username}</span>
              <span className="user-role">Creator</span>
            </div>
          </div>
        )}
        
        <button className="btn-icon-subtle" onClick={handleLogout} title="Sign Out">
          ⏻
        </button>
      </div>
    </header>
  );
}
