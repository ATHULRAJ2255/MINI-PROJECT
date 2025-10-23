import React, { useState } from 'react';
import axios from 'axios';
import './Prediction.css';

function Prediction() {
  const [formData, setFormData] = useState({
    age: '',
    creatinine_level: '',
    bun: '',
    diabetes: '0',
    hypertension: '0',
    gfr: '',
    urine_output: ''
  });
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    
    try {
      const response = await axios.post('http://localhost:5000/api/predict', formData);
      setPrediction(response.data);
    } catch (error) {
      setError(error.response?.data?.error || 'Prediction failed. Please try again.');
    }
    setLoading(false);
  };

  const resetForm = () => {
    setFormData({
      age: '',
      creatinine_level: '',
      bun: '',
      diabetes: '0',
      hypertension: '0',
      gfr: '',
      urine_output: ''
    });
    setPrediction(null);
    setError('');
  };

  const getRiskColor = (riskLevel) => {
    return riskLevel === 'HIGH' ? '#dc3545' : '#28a745';
  };

  const getCkdColor = (hasCkd, stage) => {
    if (!hasCkd) return '#28a745';
    
    const stageNumber = stage.split(' ')[1]; // Get "1", "2", "3a", etc.
    if (stageNumber.includes('1') || stageNumber.includes('2')) return '#ffc107';
    if (stageNumber.includes('3')) return '#fd7e14';
    if (stageNumber.includes('4')) return '#dc3545';
    if (stageNumber.includes('5')) return '#6f42c1';
    return '#6c757d';
  };

  const getRecommendations = (result) => {
    const recommendations = [];
    
    if (result.dialysis_needed) {
      recommendations.push("🔴 Immediate nephrology consultation recommended");
      recommendations.push("🔴 Consider dialysis initiation protocol");
      recommendations.push("🔴 Emergency medical attention advised");
    }
    
    if (result.ckd_status.has_ckd) {
      if (result.ckd_status.ckd_stage.includes('Stage 4') || result.ckd_status.ckd_stage.includes('Stage 5')) {
        recommendations.push("🟡 Regular nephrology follow-up needed");
        recommendations.push("🟡 Monitor blood pressure and diabetes control");
        recommendations.push("🟡 Dietary modifications recommended");
      } else if (result.ckd_status.ckd_stage.includes('Stage 3')) {
        recommendations.push("🟢 Continue regular kidney function monitoring");
        recommendations.push("🟢 Maintain healthy lifestyle and diet");
        recommendations.push("🟢 Control blood pressure and blood sugar");
      } else {
        recommendations.push("🟢 Regular health checkups recommended");
        recommendations.push("🟢 Maintain current healthy lifestyle");
      }
    }
    
    if (result.ckd_status.risk_factors.includes("High Creatinine")) {
      recommendations.push("⚡ Review medication and hydration status");
    }
    
    if (result.ckd_status.risk_factors.includes("Low Urine Output")) {
      recommendations.push("💧 Assess fluid balance and hydration");
    }
    
    if (result.ckd_status.risk_factors.includes("Elevated BUN")) {
      recommendations.push("🥩 Monitor protein intake and hydration");
    }
    
    if (result.ckd_status.risk_factors.includes("Advanced Age")) {
      recommendations.push("👴 Age-appropriate kidney health monitoring");
    }
    
    if (recommendations.length === 0) {
      recommendations.push("✅ Continue regular health checkups");
      recommendations.push("✅ Maintain current healthy lifestyle");
      recommendations.push("✅ Stay hydrated and maintain balanced diet");
    }
    
    return (
      <ul>
        {recommendations.map((rec, index) => (
          <li key={index}>{rec}</li>
        ))}
      </ul>
    );
  };

  return (
    <div className="prediction-container">
      <div className="prediction-header">
        <h2>Kidney Disease Prediction</h2>
        <p>Enter patient clinical parameters to predict dialysis requirement and assess kidney health</p>
      </div>
      
      <div className="prediction-content">
        <form onSubmit={handleSubmit} className="prediction-form card">
          <h3>Patient Information</h3>
          
          <div className="form-row">
            <div className="form-group">
              <label>Age (years)</label>
              <input
                type="number"
                name="age"
                value={formData.age}
                onChange={handleChange}
                min="0"
                max="120"
                required
                placeholder="Enter age"
              />
            </div>
            
            <div className="form-group">
              <label>Creatinine Level (mg/dL)</label>
              <input
                type="number"
                step="0.01"
                name="creatinine_level"
                value={formData.creatinine_level}
                onChange={handleChange}
                min="0"
                required
                placeholder="e.g., 1.2"
              />
              <small>Normal range: 0.6-1.2 mg/dL</small>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>BUN - Blood Urea Nitrogen (mg/dL)</label>
              <input
                type="number"
                step="0.1"
                name="bun"
                value={formData.bun}
                onChange={handleChange}
                min="0"
                required
                placeholder="e.g., 15.0"
              />
              <small>Normal range: 7-20 mg/dL</small>
            </div>
            
            <div className="form-group">
              <label>GFR - Glomerular Filtration Rate (mL/min/1.73m²)</label>
              <input
                type="number"
                step="0.1"
                name="gfr"
                value={formData.gfr}
                onChange={handleChange}
                min="0"
                required
                placeholder="e.g., 90.0"
              />
              <small>Normal: &gt;90, CKD: &lt;60</small>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Urine Output (mL/day)</label>
              <input
                type="number"
                name="urine_output"
                value={formData.urine_output}
                onChange={handleChange}
                min="0"
                required
                placeholder="e.g., 1500"
              />
              <small>Normal: 800-2000 mL/day</small>
            </div>
            
            <div className="form-group">
              <label>Diabetes</label>
              <select name="diabetes" value={formData.diabetes} onChange={handleChange}>
                <option value="0">No</option>
                <option value="1">Yes</option>
              </select>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Hypertension</label>
              <select name="hypertension" value={formData.hypertension} onChange={handleChange}>
                <option value="0">No</option>
                <option value="1">Yes</option>
              </select>
            </div>
          </div>

          <div className="form-actions">
            <button 
              type="submit" 
              className="btn btn-primary"
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="spinner"></span>
                  Analyzing...
                </>
              ) : (
                'Get Comprehensive Assessment'
              )}
            </button>
            <button 
              type="button" 
              onClick={resetForm} 
              className="btn btn-secondary"
            >
              Clear Form
            </button>
          </div>
        </form>

        {error && (
          <div className="error-message card">
            <h4>Error</h4>
            <p>{error}</p>
          </div>
        )}

        {prediction && (
          <div className="prediction-result card">
            <div className="result-details">
              {/* Top Row: Dialysis Prediction (Left) and Kidney Health Assessment (Right) */}
              <div className="result-top-row">
                {/* Dialysis Prediction Section - Left */}
                <div className="result-section left-section">
                  <h4>Dialysis Prediction</h4>
                  <div className="result-item">
                    <label>Dialysis Needed:</label>
                    <span className={prediction.dialysis_needed ? 'result-critical' : 'result-normal'}>
                      {prediction.dialysis_needed ? 'YES' : 'NO'}
                    </span>
                  </div>
                  
                  <div className="result-item">
                    <label>Probability Score:</label>
                    <span className="probability">
                      {(prediction.probability * 100).toFixed(2)}%
                    </span>
                  </div>
                  
                  <div className="result-item">
                    <label>Risk Level:</label>
                    <span 
                      className="risk-level"
                      style={{ color: getRiskColor(prediction.risk_level) }}
                    >
                      {prediction.risk_level}
                    </span>
                  </div>
                </div>

                {/* Kidney Health Assessment Section - Right */}
                <div className="result-section right-section">
                  <h4>Kidney Health Assessment</h4>
                  <div className="result-item">
                    <label>CKD Status:</label>
                    <span className={prediction.ckd_status.has_ckd ? 'result-warning' : 'result-normal'}>
                      {prediction.ckd_status.has_ckd ? 'CKD Detected' : 'No CKD'}
                    </span>
                  </div>
                  
                  <div className="result-item">
                    <label>CKD Stage:</label>
                    <span 
                      className="ckd-stage"
                      style={{ 
                        background: getCkdColor(prediction.ckd_status.has_ckd, prediction.ckd_status.ckd_stage),
                        color: prediction.ckd_status.has_ckd ? 'white' : '#155724'
                      }}
                    >
                      {prediction.ckd_status.ckd_stage}
                    </span>
                  </div>       
                </div>
              </div>

              {/* Medical Recommendations Section - Bottom Center */}
              <div className="result-section bottom-section">
                <h4>Medical Recommendations</h4>
                <div className="recommendation-text">
                  {getRecommendations(prediction)}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default Prediction;