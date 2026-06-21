import axios from 'axios';

const client = axios.create({
  baseURL: '',
  withCredentials: true,
  headers: { 'Content-Type': 'application/json' },
});

const AUTH_FREE_ENDPOINTS = ['/api/auth/login/', '/api/auth/register/'];

function isAuthFreeRequest(url = '') {
  try {
    const path = new URL(url, window.location.origin).pathname;
    return AUTH_FREE_ENDPOINTS.includes(path);
  } catch {
    return AUTH_FREE_ENDPOINTS.some((endpoint) => url.endsWith(endpoint));
  }
}

// CSRF token'ı cookie'den oku
function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(';').shift();
}

client.interceptors.request.use((config) => {
  const token = getCookie('csrftoken');
  if (token) config.headers['X-CSRFToken'] = token;
  // JWT varsa ekle; login/register isteklerinde eski token gonderme.
  const jwt = localStorage.getItem('access_token');
  if (jwt && !isAuthFreeRequest(config.url)) {
    config.headers['Authorization'] = `Bearer ${jwt}`;
  }
  return config;
});

client.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const payload = JSON.stringify(error.response?.data || '').toLowerCase();
    if (status === 401 && payload.includes('token')) {
      localStorage.removeItem('access_token');
    }
    return Promise.reject(error);
  }
);

export default client;
