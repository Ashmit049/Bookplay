import React from 'react';
import { NavLink, Link } from 'react-router-dom';

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <Link to="/dashboard" className="sidebar-brand">
        <img src="/logo.png" alt="BookPlay" className="logo-img" />
        <span>BookPlay</span>
      </Link>
      
      <div className="sidebar-nav">
        <NavLink to="/" end className={({isActive}) => `sidebar-link ${isActive ? 'active' : ''}`}>
          <span className="icon">🏠</span> Home
        </NavLink>
        <NavLink to="/dashboard" className={({isActive}) => `sidebar-link ${isActive ? 'active' : ''}`}>
          <span className="icon">📚</span> My Library
        </NavLink>
        <NavLink to="/upload" className={({isActive}) => `sidebar-link ${isActive ? 'active' : ''}`}>
          <span className="icon">✦</span> Generate Book
        </NavLink>
        <NavLink to="/stats" className={({isActive}) => `sidebar-link ${isActive ? 'active' : ''}`}>
          <span className="icon">📊</span> Statistics
        </NavLink>

        <div className="sidebar-divider" />

        <NavLink to="/profile" className={({isActive}) => `sidebar-link ${isActive ? 'active' : ''}`}>
          <span className="icon">⚙️</span> Settings
        </NavLink>
      </div>

      <div className="sidebar-footer">
        <div className="pro-banner">
          <h4>Pro Workspace</h4>
          <p>Unlimited high-res audio</p>
        </div>
      </div>
    </aside>
  );
}
