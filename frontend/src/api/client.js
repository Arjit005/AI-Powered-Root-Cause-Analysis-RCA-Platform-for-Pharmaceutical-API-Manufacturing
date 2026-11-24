import axios from 'axios';

let rawBase = import.meta.env.VITE_API_BASE_URL || '';
if (rawBase && !rawBase.endsWith('/api')) {
  rawBase = `${rawBase.replace(/\/+$/, '')}/api`;
}

const api = axios.create({
  baseURL: rawBase || '/api',
  timeout: 45000,
});

export default api;
