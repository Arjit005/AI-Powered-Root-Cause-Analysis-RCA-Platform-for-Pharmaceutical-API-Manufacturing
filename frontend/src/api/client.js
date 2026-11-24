import axios from 'axios';

let rawBase = (import.meta.env.VITE_API_BASE_URL || '').trim();

// Strip any trailing slashes first
rawBase = rawBase.replace(/\/+$/, '');

// Ensure clean single /api suffix without duplication
if (rawBase) {
  if (!rawBase.endsWith('/api')) {
    rawBase = `${rawBase}/api`;
  }
} else {
  rawBase = '/api';
}

const api = axios.create({
  baseURL: rawBase,
  timeout: 90000, // 90s generous timeout to account for Render free-tier cold boot
});

export default api;
