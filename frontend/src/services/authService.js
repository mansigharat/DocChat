import api from './api';

export async function loginUser({ username, password }) {
  const response = await api.post(
    '/api/token/',
    { username, password },
    { skipAuth: true }
  );
  return response.data;
}

export async function registerUser({ username, email, password }) {
  const response = await api.post(
    '/register/',
    { username, email, password },
    { skipAuth: true }
  );
  return response.data;
}

export async function refreshAccessToken(refresh) {
  const response = await api.post(
    '/api/token/refresh/',
    { refresh },
    { skipAuth: true }
  );
  return response.data;
}
