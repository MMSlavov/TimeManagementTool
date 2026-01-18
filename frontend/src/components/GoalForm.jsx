import { useState } from 'react';
import { goalsApi } from '../api/client';
import './GoalForm.css';

function GoalForm({ onGoalCreated }) {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    category: 'personal',
    deadline: '',
    priority: 3,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const categories = ['fitness', 'career', 'learning', 'personal'];

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const payload = {
        ...formData,
        priority: parseInt(formData.priority),
        deadline: formData.deadline ? new Date(formData.deadline).toISOString() : null,
      };

      const response = await goalsApi.create(payload);
      
      // Reset form
      setFormData({
        title: '',
        description: '',
        category: 'personal',
        deadline: '',
        priority: 3,
      });

      if (onGoalCreated) {
        onGoalCreated(response.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create goal');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="goal-form">
      <h2>Create New Goal</h2>
      {error && <div className="error-message">{error}</div>}
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="title">Goal Title *</label>
          <input
            type="text"
            id="title"
            name="title"
            value={formData.title}
            onChange={handleChange}
            required
            placeholder="e.g., Learn Python programming"
          />
        </div>

        <div className="form-group">
          <label htmlFor="description">Description</label>
          <textarea
            id="description"
            name="description"
            value={formData.description}
            onChange={handleChange}
            rows="4"
            placeholder="Describe your goal and what you want to achieve..."
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="category">Category *</label>
            <select
              id="category"
              name="category"
              value={formData.category}
              onChange={handleChange}
              required
            >
              {categories.map(cat => (
                <option key={cat} value={cat}>
                  {cat.charAt(0).toUpperCase() + cat.slice(1)}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="priority">Priority (1-5)</label>
            <input
              type="number"
              id="priority"
              name="priority"
              value={formData.priority}
              onChange={handleChange}
              min="1"
              max="5"
            />
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="deadline">Deadline (optional)</label>
          <input
            type="datetime-local"
            id="deadline"
            name="deadline"
            value={formData.deadline}
            onChange={handleChange}
          />
        </div>

        <button type="submit" disabled={loading} className="btn-primary">
          {loading ? 'Creating...' : 'Create Goal'}
        </button>
      </form>
    </div>
  );
}

export default GoalForm;
