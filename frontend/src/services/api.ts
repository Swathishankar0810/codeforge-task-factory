import axios from 'axios';
import { Task, FeedbackReport, SkillProfile } from '../types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const CodeForgeAPI = {
  // Tasks
  getTasks: async (): Promise<Task[]> => {
    const { data } = await apiClient.get('/tasks');
    return data;
  },

  getTaskById: async (id: string): Promise<Task> => {
    const { data } = await apiClient.get(`/tasks/${id}`);
    return data;
  },

  getTaskVerification: async (id: string) => {
    const { data } = await apiClient.get(`/tasks/${id}/verification`);
    return data;
  },

  generateTask: async (payload: { source_type: string; prompt_or_goal: string; target_difficulty: string }) => {
    const { data } = await apiClient.post('/tasks/generate', payload);
    return data;
  },

  // Submissions & Grading
  submitSolution: async (taskId: string, code: string) => {
    const { data } = await apiClient.post('/submissions', { task_id: taskId, code });
    return data;
  },

  // Repositories
  scanRepository: async (pathOrUrl: string, name?: string) => {
    const { data } = await apiClient.post('/repositories/scan', { url_or_path: pathOrUrl, name });
    return data;
  },

  // Learner Profile & Adaptive Progression
  getLearnerProfile: async (): Promise<SkillProfile> => {
    const { data } = await apiClient.get('/learners/profile');
    return data;
  },

  getAdaptiveRecommendation: async () => {
    const { data } = await apiClient.get('/learners/recommendation');
    return data;
  },

  // Admin Quality Dashboard
  getAdminDashboard: async () => {
    const { data } = await apiClient.get('/admin/quality-dashboard');
    return data;
  },
};
