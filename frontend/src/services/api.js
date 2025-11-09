/**
 * API Service
 * Handles all API calls to the backend
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Student Management
export const registerStudent = async (studentData) => {
  const response = await api.post('/api/student/register', studentData);
  return response.data;
};

export const getStudent = async (studentId) => {
  const response = await api.get(`/api/student/${studentId}`);
  return response.data;
};

export const updateStudent = async (studentId, updateData) => {
  const response = await api.put(`/api/student/${studentId}`, updateData);
  return response.data;
};

export const getStudentMemory = async (studentId) => {
  const response = await api.get(`/api/student/${studentId}/memory`);
  return response.data;
};

export const saveStudentIdea = async (studentId, idea, category = 'general') => {
  const response = await api.post(`/api/student/${studentId}/idea`, null, {
    params: { idea, category }
  });
  return response.data;
};

// Chat
export const sendMessage = async (studentId, message) => {
  const response = await api.post('/api/chat/message', {
    student_id: studentId,
    message: message
  });
  return response.data;
};

export const getChatHistory = async (studentId, limit = 20) => {
  const response = await api.get(`/api/chat/history/${studentId}`, {
    params: { limit }
  });
  return response.data;
};

// Analytics
export const getMoodHistory = async (studentId, days = 7) => {
  const response = await api.get(`/api/analytics/mood/${studentId}`, {
    params: { days }
  });
  return response.data;
};

export const getMoodReport = async (studentId, periodDays = 7) => {
  const response = await api.get(`/api/analytics/report/${studentId}`, {
    params: { period_days: periodDays }
  });
  return response.data;
};

export const getSentimentTrends = async (studentId, days = 7) => {
  const response = await api.get(`/api/analytics/sentiment/${studentId}`, {
    params: { days }
  });
  return response.data;
};

export const getAnalyticsDashboard = async (studentId) => {
  const response = await api.get(`/api/analytics/dashboard/${studentId}`);
  return response.data;
};

// Engagement
export const getThoughtOfDay = async () => {
  const response = await api.get('/api/engagement/thought-of-day');
  return response.data;
};

export const getFunFact = async () => {
  const response = await api.get('/api/engagement/fun-fact');
  return response.data;
};

export const getBrainTeaser = async () => {
  const response = await api.get('/api/engagement/brain-teaser');
  return response.data;
};

export const getReward = async (rewardType, context = '') => {
  const response = await api.get(`/api/engagement/reward/${rewardType}`, {
    params: { context }
  });
  return response.data;
};

export const getMotivationalContent = async (context = 'general') => {
  const response = await api.get('/api/engagement/motivation', {
    params: { context }
  });
  return response.data;
};

export default api;
