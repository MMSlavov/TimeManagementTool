import { useState, useEffect } from 'react';
import { tasksApi } from '../api/client';
import { aiApi } from '../api/ai';
import './Calendar.css';

function Calendar({ refresh }) {
  const [tasks, setTasks] = useState([]);
  const [currentDate, setCurrentDate] = useState(new Date());
  const [loading, setLoading] = useState(true);
  const [selectedDate, setSelectedDate] = useState(null);
  const [viewMode, setViewMode] = useState('month'); // 'month' or 'day'
  const [generatingTasksForDay, setGeneratingTasksForDay] = useState(false);
  const [draggedTask, setDraggedTask] = useState(null);
  const [dragOverIndex, setDragOverIndex] = useState(null);

  useEffect(() => {
    fetchTasks();
  }, [refresh]);

  const fetchTasks = async () => {
    try {
      setLoading(true);
      const response = await tasksApi.getAll();
      setTasks(response.data);
    } catch (err) {
      console.error('Failed to load tasks:', err);
    } finally {
      setLoading(false);
    }
  };

  const getDaysInMonth = (date) => {
    const year = date.getFullYear();
    const month = date.getMonth();
    const firstDay = new Date(year, month, 1);
    const lastDay = new Date(year, month + 1, 0);
    const daysInMonth = lastDay.getDate();
    const startingDayOfWeek = firstDay.getDay();

    return { daysInMonth, startingDayOfWeek, year, month };
  };

  const getTasksForDate = (date) => {
    const dateStr = date.toISOString().split('T')[0];
    return tasks
      .filter(task => {
        if (!task.due_date) return false;
        const taskDate = new Date(task.due_date).toISOString().split('T')[0];
        return taskDate === dateStr;
      })
      .sort((a, b) => {
        // Sort by start_time if available, then by priority
        if (a.start_time && b.start_time) {
          return a.start_time.localeCompare(b.start_time);
        }
        return b.priority - a.priority; // Fallback to priority
      });
  };

  const getPriorityColor = (priority) => {
    const colors = {
      5: '#dc2626', // red - very high
      4: '#ea580c', // orange - high
      3: '#eab308', // yellow - medium
      2: '#16a34a', // green - low
      1: '#0891b2'  // cyan - very low
    };
    return colors[priority] || colors[3];
  };

  const formatTime = (timeString) => {
    if (!timeString) return null;
    try {
      // Handle both "HH:MM" and "HH:MM:SS" formats
      const [hours, minutes] = timeString.split(':');
      return `${hours}:${minutes}`;
    } catch {
      return null;
    }
  };

  const isTaskActive = (task) => {
    if (!task.start_time || !task.end_time) return false;
    
    const now = new Date();
    const [startHours, startMins] = task.start_time.split(':');
    const [endHours, endMins] = task.end_time.split(':');
    
    const startTime = new Date();
    startTime.setHours(parseInt(startHours), parseInt(startMins), 0);
    
    const endTime = new Date();
    endTime.setHours(parseInt(endHours), parseInt(endMins), 0);
    
    return now >= startTime && now < endTime;
  };

  const handleDragStart = (e, task) => {
    setDraggedTask(task);
    e.dataTransfer.effectAllowed = 'move';
  };

  const handleDragOver = (e, index) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
    setDragOverIndex(index);
  };

  const handleDragLeave = () => {
    setDragOverIndex(null);
  };

  const handleDrop = async (e, targetIndex, dayTasks) => {
    e.preventDefault();
    setDragOverIndex(null);
    
    if (!draggedTask) return;

    const sourceIndex = dayTasks.findIndex(t => t.id === draggedTask.id);
    if (sourceIndex === targetIndex) {
      setDraggedTask(null);
      return;
    }

    // Reorder tasks locally
    const newTasks = [...dayTasks];
    newTasks.splice(sourceIndex, 1);
    newTasks.splice(targetIndex, 0, draggedTask);

    // Update the order (you could add an order field in the backend)
    setTasks(prevTasks => {
      const updated = [...prevTasks];
      const dateStr = selectedDate.toISOString().split('T')[0];
      
      const dateTaskIndices = updated
        .map((t, i) => ({ index: i, task: t }))
        .filter(({ task }) => {
          if (!task.due_date) return false;
          const taskDate = new Date(task.due_date).toISOString().split('T')[0];
          return taskDate === dateStr;
        })
        .map(({ index }) => index);

      newTasks.forEach((task, newIndex) => {
        updated[dateTaskIndices[newIndex]] = task;
      });

      return updated;
    });

    setDraggedTask(null);
  };

  const handleDayClick = (date) => {
    setSelectedDate(date);
    setViewMode('day');
  };

  const handleBackToMonth = () => {
    setViewMode('month');
    setSelectedDate(null);
  };

  const renderCalendar = () => {
    const { daysInMonth, startingDayOfWeek, year, month } = getDaysInMonth(currentDate);
    const days = [];

    // Empty cells for days before month starts
    for (let i = 0; i < startingDayOfWeek; i++) {
      days.push(<div key={`empty-${i}`} className="calendar-day empty"></div>);
    }

    // Days of the month
    for (let day = 1; day <= daysInMonth; day++) {
      const date = new Date(year, month, day);
      const dayTasks = getTasksForDate(date);
      const isToday = new Date().toDateString() === date.toDateString();
      // Show only preview (max 3 tasks)
      const previewTasks = dayTasks.slice(0, 3);
      const hasMoreTasks = dayTasks.length > 3;

      days.push(
        <div 
          key={day} 
          className={`calendar-day ${isToday ? 'today' : ''}`}
          onClick={() => handleDayClick(date)}
        >
          <div className="day-number">{day}</div>
          <div className="day-tasks">
            {previewTasks.map((task) => (
              <div
                key={task.id}
                className="task-pill"
                style={{ borderLeftColor: getPriorityColor(task.priority) }}
                title={`${task.title} - Priority: ${task.priority}${task.estimated_duration_minutes ? ` - ${task.estimated_duration_minutes} min` : ''}`}
              >
                <span className="task-pill-title">
                  {task.ai_generated && '🤖 '}
                  {task.title.length > 20 ? task.title.substring(0, 20) + '...' : task.title}
                </span>
              </div>
            ))}
            {hasMoreTasks && (
              <div className="task-pill more-tasks">
                <span className="task-pill-title">+{dayTasks.length - 3} more</span>
              </div>
            )}
          </div>
        </div>
      );
    }

    return days;
  };

  const changeMonth = (delta) => {
    setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() + delta, 1));
  };

  const handleGenerateTasksForDay = async () => {
    if (!selectedDate) return;

    setGeneratingTasksForDay(true);
    try {
      // Format date as YYYY-MM-DD
      const formatter = new Intl.DateTimeFormat('en-CA', { // 'en-CA' uses YYYY-MM-DD format
        year: 'numeric',
        month: '2-digit',
        day: '2-digit'
      });
      const dateStr = formatter.format(selectedDate);
      const response = await aiApi.generateTasksForDay(dateStr);
      
      // Refresh tasks
      fetchTasks();
    } catch (err) {
      const errorMsg = err.response?.data?.detail || 'Failed to generate tasks. Check your API configuration.';
      alert(errorMsg);
      console.error(err);
    } finally {
      setGeneratingTasksForDay(false);
    }
  };

  const monthNames = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
  ];

  if (loading) return <div className="loading">Loading calendar...</div>;

  // Day View
  if (viewMode === 'day' && selectedDate) {
    const dayTasks = getTasksForDate(selectedDate);
    return (
      <div className="calendar-container day-view">
        <div className="day-view-header">
          <button onClick={handleBackToMonth} className="btn-back">← Back to Calendar</button>
          <h2>{selectedDate.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })}</h2>
          <div style={{ width: '120px' }}></div>
        </div>

        <div className="day-view-actions">
          <button 
            onClick={handleGenerateTasksForDay} 
            className="btn-ai" 
            disabled={generatingTasksForDay}
          >
            {generatingTasksForDay ? '🤖 Generating...' : '🤖 Generate Tasks for This Day'}
          </button>
        </div>

        <div className="day-view-tasks">
          {dayTasks.length > 0 ? (
            dayTasks.map((task, index) => {
              const isActive = isTaskActive(task);
              return (
                <div 
                  key={task.id} 
                  className={`schedule-task-item ${isActive ? 'active-task' : ''}`}
                  draggable
                  onDragStart={(e) => handleDragStart(e, task)}
                  onDragOver={(e) => handleDragOver(e, index)}
                  onDragLeave={handleDragLeave}
                  onDrop={(e) => handleDrop(e, index, dayTasks)}
                  style={{
                    opacity: dragOverIndex === index ? 0.5 : 1,
                    transition: 'opacity 0.2s'
                  }}
                >
                  {isActive && <div className="active-indicator">🔴 ACTIVE NOW</div>}
                  <div className="schedule-task-header">
                    <div className="schedule-task-title-group">
                      <span className="schedule-task-title">{task.ai_generated && '🤖 '}{task.title}</span>
                      {(task.start_time || task.end_time) && (
                        <span className="schedule-task-time">
                          {formatTime(task.start_time)} - {formatTime(task.end_time)}
                        </span>
                      )}
                    </div>
                    <span className="schedule-task-priority" style={{ background: getPriorityColor(task.priority) }}>P{task.priority}</span>
                  </div>
                  {task.description && <p className="schedule-task-description">{task.description}</p>}
                </div>
              );
            })
          ) : (
            <p className="no-tasks">No tasks scheduled for this day</p>
          )}
        </div>
      </div>
    );
  }

  // Month View
  return (
    <div className="calendar-container month-view">
      <div className="calendar-header">
        <button onClick={() => changeMonth(-1)} className="btn-nav">‹</button>
        <h2>{monthNames[currentDate.getMonth()]} {currentDate.getFullYear()}</h2>
        <button onClick={() => changeMonth(1)} className="btn-nav">›</button>
      </div>

      <div className="calendar-weekdays">
        <div>Sun</div>
        <div>Mon</div>
        <div>Tue</div>
        <div>Wed</div>
        <div>Thu</div>
        <div>Fri</div>
        <div>Sat</div>
      </div>

      <div className="calendar-grid">
        {renderCalendar()}
      </div>
    </div>
  );
}

export default Calendar;
