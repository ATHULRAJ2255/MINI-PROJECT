from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import pymongo
import bcrypt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import xgboost as xgb
import joblib
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET', 'your-secret-key')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
jwt = JWTManager(app)

# MongoDB Connection
client = pymongo.MongoClient(os.getenv('MONGO_URI', 'mongodb://localhost:27017/'))
db = client['ckd_prediction']
users_collection = db['users']
predictions_collection = db['predictions']

# Load trained model (prefer tuned model if available)
MODEL_PATHS = [
    'trained_model/xgboost_tuned_model.pkl',
    'trained_model/xgboost_model.pkl',
    'trained_model/lightgbm_model.pkl',
    'trained_model/random_forest_model.pkl'
]
SCALER_PATH = 'trained_model/scaler.pkl'

model = None
scaler = None

for model_path in MODEL_PATHS:
    try:
        model = joblib.load(model_path)
        scaler = joblib.load(SCALER_PATH)
        print(f"Model loaded successfully: {model_path}")
        break
    except:
        continue

if model is None:
    print("No trained model found. Please train the model first.")

# CKD Status Prediction Function - ADD THIS FUNCTION
def predict_ckd_status(features_dict):
    """
    Predict CKD status based on clinical guidelines
    """
    age = float(features_dict['age'])
    creatinine = float(features_dict['creatinine_level'])
    gfr = float(features_dict['gfr'])
    urine_output = float(features_dict['urine_output'])
    bun = float(features_dict['bun'])
    
    # CKD staging based on GFR (KDIGO guidelines)
    if gfr >= 90:
        ckd_stage = "Stage 1 - Normal"
        has_ckd = False
    elif gfr >= 60:
        ckd_stage = "Stage 2 - Mild"
        has_ckd = True
    elif gfr >= 45:
        ckd_stage = "Stage 3a - Moderate"
        has_ckd = True
    elif gfr >= 30:
        ckd_stage = "Stage 3b - Moderate to Severe"
        has_ckd = True
    elif gfr >= 15:
        ckd_stage = "Stage 4 - Severe"
        has_ckd = True
    else:
        ckd_stage = "Stage 5 - Kidney Failure"
        has_ckd = True
    
    # Additional risk factors
    risk_factors = []
    if creatinine > 1.3:
        risk_factors.append("High Creatinine")
    if urine_output < 500:
        risk_factors.append("Low Urine Output")
    if bun > 20:
        risk_factors.append("Elevated BUN")
    if age > 60:
        risk_factors.append("Advanced Age")
    
    return {
        'has_ckd': has_ckd,
        'ckd_stage': ckd_stage,
        'gfr_value': gfr,
        'risk_factors': risk_factors,
        'ckd_severity': 'No CKD' if not has_ckd else ckd_stage.split(' - ')[1]
    }

@app.route('/')
def home():
    return jsonify({"message": "CKD Prediction API", "status": "active"})

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        name = data.get('name')
        
        if users_collection.find_one({'email': email}):
            return jsonify({'error': 'User already exists'}), 400
        
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        users_collection.insert_one({
            'email': email,
            'password': hashed,
            'name': name,
            'created_at': datetime.utcnow()
        })
        
        return jsonify({'message': 'User registered successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        user = users_collection.find_one({'email': email})
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password']):
            access_token = create_access_token(identity=email)
            return jsonify({
                'access_token': access_token,
                'user': {
                    'email': user['email'],
                    'name': user['name']
                }
            }), 200
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict', methods=['POST'])
@jwt_required()
def predict():
    try:
        if model is None or scaler is None:
            return jsonify({'error': 'Model not loaded. Please train the model first.'}), 500
            
        data = request.get_json()
        
        # Validate input
        required_fields = ['age', 'creatinine_level', 'bun', 'diabetes', 'hypertension', 'gfr', 'urine_output']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        features = [
            float(data['age']),
            float(data['creatinine_level']),
            float(data['bun']),
            int(data['diabetes']),
            int(data['hypertension']),
            float(data['gfr']),
            float(data['urine_output'])
        ]
        
        # Scale features
        features_array = np.array(features).reshape(1, -1)
        scaled_features = scaler.transform(features_array)
        
        # Make dialysis prediction
        prediction = model.predict(scaled_features)
        probability = model.predict_proba(scaled_features)
        
        # Get CKD status - NOW THIS FUNCTION IS DEFINED
        ckd_info = predict_ckd_status(data)
        
        result = {
            'dialysis_needed': bool(prediction[0]),
            'probability': float(probability[0][1]),
            'risk_level': 'HIGH' if prediction[0] else 'LOW',
            'ckd_status': ckd_info,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Save prediction to database
        current_user = get_jwt_identity()
        predictions_collection.insert_one({
            'user_email': current_user,
            'features': data,
            'prediction': result,
            'created_at': datetime.utcnow()
        })
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/prediction-history', methods=['GET'])
@jwt_required()
def prediction_history():
    try:
        current_user = get_jwt_identity()
        history = list(predictions_collection.find(
            {'user_email': current_user},
            {'_id': 0, 'user_email': 0}
        ).sort('created_at', -1).limit(20))
        
        # Convert ObjectId to string for JSON serialization
        for item in history:
            if '_id' in item:
                item['_id'] = str(item['_id'])
        
        return jsonify(history), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/model-info', methods=['GET'])
def model_info():
    try:
        if model is None:
            return jsonify({'error': 'No model loaded'}), 404
            
        info = {
            'model_type': str(type(model)).split("'")[1].split('.')[-1],
            'features': ['Age', 'Creatinine_Level', 'BUN', 'Diabetes', 'Hypertension', 'GFR', 'Urine_Output'],
            'target': 'Dialysis_Needed',
            'status': 'loaded'
        }
        return jsonify(info), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=os.getenv('DEBUG', True), port=5000, host='0.0.0.0')