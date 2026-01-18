import { useState, useEffect } from 'react';
import { goalsApi } from '../api/client';
import { aiApi } from '../api/ai';
import './GoalList.css';

function GoalList({ refresh }) {
  const [goals, setGoals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedGoal, setSelectedGoal] = useState(null);
  const [generatingTasks, setGeneratingTasks] = useState(false);

  useEffect(() => {
    fetchGoals();
  }, [refresh]);

  const fetchGoals = async () => {
    try {
      setLoading(true);
      const response = await goalsApi.getAll();
      setGoals(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to load goals');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this goal?')) {
      return;
    }

    try {
      await goalsApi.delete(id);
      setGoals(goals.filter(g => g.id !== id));
    } catch (err) {
      alert('Failed to delete goal');
    }
  };

  const viewGoalDetails = async (goalId) => {
    try {
      const response = await goalsApi.getById(goalId);
      setSelectedGoal(response.data);
    } catch (err) {
      alert('Failed to load goal details');
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'No deadline';
    return new Date(dateString).toLocaleDateString();
  };

  const getPriorityLabel = (priority) => {
    const labels = { 1: 'Very Low', 2: 'Low', 3: 'Medium', 4: 'High', 5: 'Very High' };
    return labels[priority] || 'Medium';
  };

  const getStatusBadge = (status) => {
    const badges = {
      active: '🟢 Active',
      completed: '✅ Completed',
      paused: '⏸️ Paused',
      abandoned: '❌ Abandoned'
    };
    return badges[status] || status;
  };

  if (loading) return <div className="loading">Loading goals...</div>;
  if (error) return <div className="error">{error}</div>;

  return (
    <div className="goal-list">
      <h2>Your Goals ({goals.length})</h2>
      
      {goals.length === 0 ? (
        <div className="empty-state">
          <p>No goals yet. Create your first goal to get started!</p>
        </div>
      ) : (
        <div className="goals-grid">
          {goals.map(goal => (
            <div key={goal.id} className="goal-card">
              <div className="goal-header">
                <h3>{goal.title}</h3>
                <span className="category-badge">{goal.category}</span>
              </div>
              
              <p className="goal-description">
                {goal.description || 'No description'}
              </p>
              
              <div className="goal-meta">
                <span className="status">{getStatusBadge(goal.status)}</span>
                <span className="priority">Priority: {getPriorityLabel(goal.priority)}</span>
                <span className="deadline">Due: {formatDate(goal.deadline)}</span>
              </div>
              
              <div className="goal-actions">
                <button onClick={() => viewGoalDetails(goal.id)} className="btn-secondary">
                  View Details
                </button>
                <button onClick={() => handleDelete(goal.id)} className="btn-danger">
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {selectedGoal && (
        <div className="modal" onClick={() => setSelectedGoal(null)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h2>{selectedGoal.title}</h2>
            <p><strong>Category:</strong> {selectedGoal.category}</p>
            <p><strong>Status:</strong> {selectedGoal.status}</p>
            <p><strong>Priority:</strong> {getPriorityLabel(selectedGoal.priority)}</p>
            <p><strong>Deadline:</strong> {formatDate(selectedGoal.deadline)}</p>
            <p><strong>Description:</strong> {selectedGoal.description || 'No description'}</p>
            <br></br>
            <h3>Tasks ({selectedGoal.tasks?.length || 0})</h3>
            {selectedGoal.tasks && selectedGoal.tasks.length > 0 ? (
              <ul>
                {selectedGoal.tasks.map(task => (
                  <li key={task.id} className="task-item">
                    <span className={`task-title task-status-${task.status}`}>
                      {task.ai_generated && '🤖 '}{task.title}
                    </span>
                    <div className="task-meta">
                      <span className="task-priority">Priority: {task.priority}</span>
                      {task.estimated_duration_minutes && (
                        <span className="task-duration">⏱️ {task.estimated_duration_minutes} min</span>
                      )}
                      <span className="task-due">Due: {formatDate(task.due_date)}</span>
                    </div>
                    {task.description && (
                      <p className="task-description">{task.description}</p>
                    )}
                  </li>
                ))}
              </ul>
            ) : (
              <div className="no-tasks">
                <p>No tasks yet for this goal.</p>
              </div>
            )}
            
            <div className="modal-actions">
              <button onClick={() => setSelectedGoal(null)} className="btn-primary">
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default GoalList;
