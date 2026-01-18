import { useState } from 'react';
import GoalForm from '../components/GoalForm';
import GoalList from '../components/GoalList';
import Calendar from '../components/Calendar';
import './Dashboard.css';

function Dashboard() {
  const [refreshKey, setRefreshKey] = useState(0);

  const handleGoalCreated = () => {
    // Trigger refresh of goal list and calendar
    setRefreshKey(prev => prev + 1);
  };

  return (
    <div className="dashboard">
      <div className="dashboard-content">
        <div className="dashboard-left">
          <div className="dashboard-section">
            <GoalForm onGoalCreated={handleGoalCreated} />
          </div>

          <div className="dashboard-section">
            <GoalList refresh={refreshKey} />
          </div>
        </div>

        <div className="dashboard-right">
          <div className="dashboard-section">
            <Calendar refresh={refreshKey} />
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
