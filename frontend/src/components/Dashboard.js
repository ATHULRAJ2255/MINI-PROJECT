import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

function Dashboard() {
  const { user } = useAuth();

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>Welcome, {user?.name}!</h1>
        <p>CKD Dialysis Prediction System</p>
      </div>

      <div className="dashboard-cards">
        <div className="dashboard-card">
          <h3>Make Prediction</h3>
          <p>Predict dialysis requirement based on patient data using our advanced ML model</p>
          <Link to="/predict" className="btn btn-primary">Start Prediction</Link>
        </div>

        <div className="dashboard-card">
          <h3>View History</h3>
          <p>Check your previous predictions and patient records</p>
          <Link to="/history" className="btn btn-secondary">View History</Link>
        </div>


      </div>

      <div className="dashboard-info">
        <div className="info-card">
          <h4>How It Works</h4>
          <ul>
            <li>Enter patient clinical parameters</li>
            <li>Our XGBoost model analyzes the data</li>
            <li>Get instant dialysis requirement prediction</li>
            <li>View probability scores and risk levels</li>
          </ul>
        </div>

        <div className="info-card">
          <h4>Features Used</h4>
          <ul>
            <li>Age</li>
            <li>Creatinine Level</li>
            <li>Blood Urea Nitrogen (BUN)</li>
            <li>Diabetes Status</li>
            <li>Hypertension Status</li>
            <li>Glomerular Filtration Rate (GFR)</li>
            <li>Urine Output</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;