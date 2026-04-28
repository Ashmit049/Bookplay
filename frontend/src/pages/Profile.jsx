import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { profileAPI } from '../api';
import { useToast } from '../context/ToastContext';

export default function Profile() {
  const { user, updateUser, logout } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  // Profile edit state
  const [username, setUsername] = useState(user?.username || '');
  const [email, setEmail] = useState(user?.email || '');
  const [profileLoading, setProfileLoading] = useState(false);

  // Password state
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [passwordLoading, setPasswordLoading] = useState(false);

  // Delete modal state
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [deleteConfirmText, setDeleteConfirmText] = useState('');
  const [deleteLoading, setDeleteLoading] = useState(false);

  async function handleProfileSave(e) {
    e.preventDefault();
    setProfileLoading(true);
    try {
      const data = await profileAPI.updateProfile(username, email);
      updateUser(data.user);
      toast.success('Profile updated successfully');
    } catch (err) {
      toast.error(err.message);
    } finally {
      setProfileLoading(false);
    }
  }

  async function handlePasswordChange(e) {
    e.preventDefault();
    if (newPassword !== confirmPassword) {
      toast.error('New passwords do not match');
      return;
    }
    setPasswordLoading(true);
    try {
      await profileAPI.changePassword(currentPassword, newPassword);
      toast.success('Password changed successfully');
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
    } catch (err) {
      toast.error(err.message);
    } finally {
      setPasswordLoading(false);
    }
  }

  async function handleDeleteAccount() {
    if (deleteConfirmText !== 'DELETE') return;
    setDeleteLoading(true);
    try {
      await profileAPI.deleteAccount();
      toast.success('Account deleted');
      navigate('/');
      window.location.reload();
    } catch (err) {
      toast.error(err.message);
      setDeleteLoading(false);
    }
  }

  if (!user) return null;

  const memberSince = new Date(user.created_at).toLocaleDateString('en-US', {
    month: 'long', day: 'numeric', year: 'numeric'
  });

  return (
    <div className="fade-up">
      <div className="profile-page">
        {/* Profile Header */}
        <div className="profile-header-card">
          <div className="profile-avatar-large">
            {user.username[0].toUpperCase()}
          </div>
          <div className="profile-header-info">
            <h1>{user.username}</h1>
            <p className="profile-email">{user.email}</p>
            <div className="profile-member-badge">
              <span className="badge-icon">✦</span>
              Member since {memberSince}
            </div>
          </div>
        </div>

        <div className="settings-grid">
          {/* Edit Profile Section */}
          <div className="settings-card">
            <div className="settings-card-header">
              <span className="settings-icon">👤</span>
              <div>
                <h3>Profile Information</h3>
                <p>Update your personal details</p>
              </div>
            </div>
            <form onSubmit={handleProfileSave} className="settings-form">
              <div className="input-group">
                <label htmlFor="profile-username">Username</label>
                <input
                  id="profile-username"
                  type="text"
                  className="input-field"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  minLength={3}
                  required
                />
              </div>
              <div className="input-group">
                <label htmlFor="profile-email">Email Address</label>
                <input
                  id="profile-email"
                  type="email"
                  className="input-field"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
              <button
                type="submit"
                className="btn btn-primary"
                disabled={profileLoading || (username === user.username && email === user.email)}
                id="save-profile-btn"
              >
                {profileLoading ? 'Saving...' : 'Save Changes'}
              </button>
            </form>
          </div>

          {/* Change Password Section */}
          <div className="settings-card">
            <div className="settings-card-header">
              <span className="settings-icon">🔒</span>
              <div>
                <h3>Change Password</h3>
                <p>Keep your account secure</p>
              </div>
            </div>
            <form onSubmit={handlePasswordChange} className="settings-form">
              <div className="input-group">
                <label htmlFor="current-password">Current Password</label>
                <input
                  id="current-password"
                  type="password"
                  className="input-field"
                  value={currentPassword}
                  onChange={(e) => setCurrentPassword(e.target.value)}
                  required
                />
              </div>
              <div className="input-group">
                <label htmlFor="new-password">New Password</label>
                <input
                  id="new-password"
                  type="password"
                  className="input-field"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  minLength={6}
                  required
                />
              </div>
              <div className="input-group">
                <label htmlFor="confirm-password">Confirm New Password</label>
                <input
                  id="confirm-password"
                  type="password"
                  className="input-field"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  minLength={6}
                  required
                />
              </div>
              <button
                type="submit"
                className="btn btn-primary"
                disabled={passwordLoading || !currentPassword || !newPassword || !confirmPassword}
                id="change-password-btn"
              >
                {passwordLoading ? 'Updating...' : 'Update Password'}
              </button>
            </form>
          </div>
        </div>

        {/* Danger Zone */}
        <div className="danger-zone-card">
          <div className="settings-card-header">
            <span className="settings-icon">⚠️</span>
            <div>
              <h3>Danger Zone</h3>
              <p>Irreversible and destructive actions</p>
            </div>
          </div>
          <div className="danger-zone-content">
            <div className="danger-item">
              <div>
                <h4>Delete Account</h4>
                <p>Permanently delete your account and all associated data, including all books, audio files, and settings. This action cannot be undone.</p>
              </div>
              <button
                className="btn btn-danger"
                onClick={() => setShowDeleteModal(true)}
                id="delete-account-trigger"
              >
                Delete Account
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Delete Confirmation Modal */}
      {showDeleteModal && (
        <div className="modal-overlay" onClick={() => setShowDeleteModal(false)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <div className="modal-icon-danger">⚠️</div>
            <h3>Delete Your Account?</h3>
            <p>This will permanently delete your account, all your books, and all generated audio. This cannot be undone.</p>
            <div className="input-group" style={{ marginTop: '16px' }}>
              <label htmlFor="delete-confirm">Type <strong>DELETE</strong> to confirm</label>
              <input
                id="delete-confirm"
                type="text"
                className="input-field"
                value={deleteConfirmText}
                onChange={(e) => setDeleteConfirmText(e.target.value)}
                placeholder="DELETE"
                autoFocus
              />
            </div>
            <div className="modal-actions">
              <button className="btn btn-ghost" onClick={() => setShowDeleteModal(false)}>
                Cancel
              </button>
              <button
                className="btn btn-danger"
                disabled={deleteConfirmText !== 'DELETE' || deleteLoading}
                onClick={handleDeleteAccount}
                id="confirm-delete-btn"
              >
                {deleteLoading ? 'Deleting...' : 'Delete My Account'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
