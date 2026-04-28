/**
 * BookPlay — API Client
 * Centralized fetch wrapper for all backend communication.
 */

const API_BASE = '/api';

async function request(endpoint, options = {}) {
  const url = `${API_BASE}${endpoint}`;

  const config = {
    credentials: 'include',
    headers: {},
    ...options,
  };

  // Only set content-type for JSON bodies (not FormData)
  if (config.body && !(config.body instanceof FormData)) {
    config.headers['Content-Type'] = 'application/json';
  }

  const response = await fetch(url, config);
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || `Request failed with status ${response.status}`);
  }

  return data;
}

// ─── Auth API ────────────────────────────────────────────────

export const authAPI = {
  signup: (username, email, password) =>
    request('/auth/signup', {
      method: 'POST',
      body: JSON.stringify({ username, email, password }),
    }),

  login: (email, password) =>
    request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),

  logout: () =>
    request('/auth/logout', { method: 'POST' }),

  getMe: () =>
    request('/auth/me'),
};

// ─── Books API ───────────────────────────────────────────────

export const booksAPI = {
  getAll: () =>
    request('/books'),

  getOne: (bookId) =>
    request(`/books/${bookId}`),

  getStatus: (bookId) =>
    request(`/books/${bookId}/status`),

  upload: (formData) =>
    request('/books/upload', {
      method: 'POST',
      body: formData,
      // Don't set Content-Type — browser will set it with boundary for FormData
    }),

  delete: (bookId) =>
    request(`/books/${bookId}`, { method: 'DELETE' }),

  regenerate: (bookId) =>
    request(`/books/${bookId}/regenerate`, { method: 'POST' }),
};

// ─── Profile API ─────────────────────────────────────────────

export const profileAPI = {
  updateProfile: (username, email) =>
    request('/auth/profile', {
      method: 'PUT',
      body: JSON.stringify({ username, email }),
    }),

  changePassword: (current_password, new_password) =>
    request('/auth/password', {
      method: 'PUT',
      body: JSON.stringify({ current_password, new_password }),
    }),

  deleteAccount: () =>
    request('/auth/account', { method: 'DELETE' }),
};

// ─── Stats API ───────────────────────────────────────────────

export const statsAPI = {
  get: () => request('/stats'),
};

// ─── Audio URL ───────────────────────────────────────────────

export function getAudioUrl(audioPath) {
  if (!audioPath) return null;
  return `${API_BASE}/audio/${audioPath}`;
}
