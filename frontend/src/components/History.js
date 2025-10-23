import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './History.css';

function History() {
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchPredictionHistory();
  }, []);

  const fetchPredictionHistory = async () => {
    try {
      const response = await axios.get('http://localhost:5000/api/prediction-history');
      setPredictions(response.data);
    } catch (error) {
      setError('Failed to load prediction history');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (riskLevel) => {
    return riskLevel === 'HIGH' ? '#dc3545' : '#28a745';
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  // Safe function to get CKD status
  const getCkdStatus = (prediction) => {
    if (!prediction.ckd_status) {
      return {
        has_ckd: false,
        ckd_stage: 'Not Available',
        gfr_value: prediction.features?.gfr || 'N/A',
        risk_factors: []
      };
    }
    return prediction.ckd_status;
  };

  if (loading) {
    return (
      <div className="history-container">
        <div className="card loading">
          <p>Loading prediction history...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="history-container">
      <div className="history-header">
        <h2>Prediction History</h2>
        <p>Your recent CKD predictions and assessments</p>
      </div>

      {error && (
        <div className="error-message card">
          <p>{error}</p>
          <button onClick={fetchPredictionHistory} className="btn btn-primary">
            Try Again
          </button>
        </div>
      )}

      {predictions.length === 0 ? (
        <div className="card empty-state">
          <h3>No Predictions Yet</h3>
          <p>You haven't made any predictions yet. Start by making your first assessment!</p>
        </div>
      ) : (
        <div className="predictions-list">
          {predictions.map((prediction, index) => {
            const ckdStatus = getCkdStatus(prediction.prediction);
            
            return (
              <div 
                key={index} 
                className="prediction-item card"
                style={{ 
                  borderLeft: `6px solid ${getRiskColor(prediction.prediction.risk_level)}`
                }}
              >
                <div className="prediction-header">
                  <div className="prediction-meta">
                    <span className="prediction-date">
                      {formatDate(prediction.created_at)}
                    </span>
                    <span 
                      className="risk-badge"
                      style={{ background: getRiskColor(prediction.prediction.risk_level) }}
                    >
                      {prediction.prediction.risk_level} RISK
                    </span>
                  </div>
                </div>

                <div className="prediction-content">
                  {/* Main Result */}
                  <div className="prediction-result">
                    <div className="result-summary">
                      <span className="result-label">Dialysis Needed:</span>
                      <span className={prediction.prediction.dialysis_needed ? 'result-critical' : 'result-normal'}>
                        {prediction.prediction.dialysis_needed ? 'YES' : 'NO'}
                      </span>
                    </div>
                    <div className="probability">
                      <span className="result-label">Confidence:</span>
                      <span className="probability-value">
                        {(prediction.prediction.probability * 100).toFixed(2)}%
                      </span>
                    </div>
                  </div>

                  {/* CKD Status */}
                  <div className="ckd-info">
                    <div className="ckd-status-item">
                      <span className="ckd-label">CKD Status:</span>
                      <span className={ckdStatus.has_ckd ? 'ckd-detected' : 'ckd-normal'}>
                        {ckdStatus.has_ckd ? 'Detected' : 'Not Detected'}
                      </span>
                    </div>
                    {ckdStatus.has_ckd && (
                      <div className="ckd-status-item">
                        <span className="ckd-label">Stage:</span>
                        <span className="ckd-stage">
                          {ckdStatus.ckd_stage.split(' - ')[0]}
                        </span>
                      </div>
                    )}
                  </div>

                  {/* Patient Data */}
                  <div className="patient-data">
                    <h4>Clinical Parameters:</h4>
                    <div className="data-grid">
                      <div className="data-item">
                        <label>Age:</label>
                        <span>{prediction.features.age} years</span>
                      </div>
                      <div className="data-item">
                        <label>Creatinine:</label>
                        <span>{prediction.features.creatinine_level} mg/dL</span>
                      </div>
                      <div className="data-item">
                        <label>BUN:</label>
                        <span>{prediction.features.bun} mg/dL</span>
                      </div>
                      <div className="data-item">
                        <label>GFR:</label>
                        <span>{prediction.features.gfr} mL/min/1.73m²</span>
                      </div>
                      <div className="data-item">
                        <label>Urine Output:</label>
                        <span>{prediction.features.urine_output} mL/day</span>
                      </div>
                      <div className="data-item">
                        <label>Diabetes:</label>
                        <span>{prediction.features.diabetes === '1' ? 'Yes' : 'No'}</span>
                      </div>
                      <div className="data-item">
                        <label>Hypertension:</label>
                        <span>{prediction.features.hypertension === '1' ? 'Yes' : 'No'}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export default History;