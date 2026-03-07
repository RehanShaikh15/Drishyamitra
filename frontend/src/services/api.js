import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
    baseURL: API_BASE,
    headers: { 'Content-Type': 'application/json' },
});

// JWT token interceptor
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('drishyamitra_token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// Response interceptor for 401 handling
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            localStorage.removeItem('drishyamitra_token');
            localStorage.removeItem('drishyamitra_user');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// ---- Auth ----
export const authAPI = {
    register: (data) => api.post('/auth/register', data),
    login: (data) => api.post('/auth/login', data),
    getMe: () => api.get('/auth/me'),
};

// ---- Photos ----
export const photosAPI = {
    upload: (formData) =>
        api.post('/photos/upload', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        }),
    list: (params) => api.get('/photos', { params }),
    get: (id) => api.get(`/photos/${id}`),
    delete: (id) => api.delete(`/photos/${id}`),
    search: (query) => api.get('/photos/search', { params: { q: query } }),
    folders: () => api.get('/photos/folders'),
    getPhotoUrl: (filename) => `${API_BASE}/photos/file/${filename}`,
    getFaceUrl: (filename) => `${API_BASE}/photos/face/${filename}`,
};

// ---- People ----
export const peopleAPI = {
    list: () => api.get('/people'),
    create: (data) => api.post('/people', data),
    update: (id, data) => api.put(`/people/${id}`, data),
    delete: (id) => api.delete(`/people/${id}`),
    getPhotos: (id) => api.get(`/people/${id}/photos`),
    labelFace: (data) => api.post('/people/label', data),
    labelFaceBatch: (data) => api.post('/people/label-batch', data),
    getUnlabeled: () => api.get('/people/unlabeled'),
    getClusters: () => api.get('/people/clusters'),
    labelClusters: (data) => api.post('/people/label-cluster', data),
};

// ---- Chat ----
export const chatAPI = {
    send: (message) => api.post('/chat', { message }),
};

// ---- Delivery ----
export const deliveryAPI = {
    history: () => api.get('/delivery/history'),
};

export default api;
