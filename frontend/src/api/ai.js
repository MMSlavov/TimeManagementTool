import api from './client';

// AI Task Generation API
export const aiApi = {
  generateTasks: (goalId, targetDate = null) => {
    const params = targetDate ? `?target_date=${targetDate}` : '';
    return api.post(`/goals/${goalId}/generate-tasks${params}`);
  },
  
  generateTasksForDay: (targetDate) => 
    api.post(`/generate-tasks-for-day?target_date=${targetDate}`),
  
  regenerateTasks: (goalId, deleteExisting = true) => 
    api.post(`/goals/${goalId}/regenerate-tasks?delete_existing=${deleteExisting}`),
};
