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
  timeout: 45000,
});

export default api;
