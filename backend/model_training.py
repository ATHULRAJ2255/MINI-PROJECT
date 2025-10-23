import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from imblearn.over_sampling import SMOTE
import xgboost as xgb
import joblib
import os

def train_models():
    # Load dataset
    df = pd.read_csv('ckd_uci.csv')
    print("Dataset loaded successfully")
    print(f"Dataset shape: {df.shape}")
    
    # Features for both predictions
    features = ['Age', 'Creatinine_Level', 'BUN', 'Diabetes', 'Hypertension', 'GFR', 'Urine_Output']
    X = df[features]
    
    # Two target variables
    y_dialysis = df['Dialysis_Needed']
    y_ckd = df['CKD_Status']
    
    print(f"\n📊 TARGET DISTRIBUTIONS:")
    print(f"Dialysis Needed: {y_dialysis.value_counts().to_dict()}")
    print(f"CKD Status: {y_ckd.value_counts().to_dict()}")
    
    # Split data
    X_train, X_test, y_dialysis_train, y_dialysis_test, y_ckd_train, y_ckd_test = train_test_split(
        X, y_dialysis, y_ckd, test_size=0.2, random_state=42, stratify=y_dialysis
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Handle class imbalance for dialysis (CKD is balanced)
    print("\n🔄 Applying SMOTE for dialysis prediction...")
    smote = SMOTE(random_state=42)
    X_dialysis_balanced, y_dialysis_balanced = smote.fit_resample(X_train_scaled, y_dialysis_train)
    
    # Train Dialysis Prediction Model
    print("\n🏥 TRAINING DIALYSIS PREDICTION MODEL...")
    dialysis_model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        random_state=42,
        scale_pos_weight=sum(y_dialysis == 0) / sum(y_dialysis == 1),
        eval_metric='logloss'
    )
    dialysis_model.fit(X_dialysis_balanced, y_dialysis_balanced)
    
    # Train CKD Status Prediction Model
    print("\n🩺 TRAINING CKD STATUS PREDICTION MODEL...")
    ckd_model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        random_state=42,
        eval_metric='logloss'
    )
    ckd_model.fit(X_train_scaled, y_ckd_train)
    
    # Evaluate both models
    print("\n" + "="*50)
    print("📈 MODEL EVALUATION RESULTS")
    print("="*50)
    
    # Dialysis Model Evaluation
    dialysis_pred = dialysis_model.predict(X_test_scaled)
    dialysis_accuracy = accuracy_score(y_dialysis_test, dialysis_pred)
    
    print(f"\n💊 DIALYSIS PREDICTION MODEL:")
    print(f"Accuracy: {dialysis_accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_dialysis_test, dialysis_pred, target_names=['No Dialysis', 'Dialysis Needed']))
    
    # CKD Model Evaluation
    ckd_pred = ckd_model.predict(X_test_scaled)
    ckd_accuracy = accuracy_score(y_ckd_test, ckd_pred)
    
    print(f"\n🩺 CKD STATUS PREDICTION MODEL:")
    print(f"Accuracy: {ckd_accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_ckd_test, ckd_pred, target_names=['No CKD', 'CKD Present']))
    
    # Feature importance for both models
    print(f"\n🎯 FEATURE IMPORTANCE:")
    dialysis_importance = pd.DataFrame({
        'feature': features,
        'dialysis_importance': dialysis_model.feature_importances_
    }).sort_values('dialysis_importance', ascending=False)
    
    ckd_importance = pd.DataFrame({
        'feature': features,
        'ckd_importance': ckd_model.feature_importances_
    }).sort_values('ckd_importance', ascending=False)
    
    print("\nDialysis Prediction - Feature Importance:")
    print(dialysis_importance)
    
    print("\nCKD Status Prediction - Feature Importance:")
    print(ckd_importance)
    
    # Save models and scaler
    os.makedirs('trained_model', exist_ok=True)
    joblib.dump(dialysis_model, 'trained_model/dialysis_model.pkl')
    joblib.dump(ckd_model, 'trained_model/ckd_model.pkl')
    joblib.dump(scaler, 'trained_model/scaler.pkl')
    
    print("\n✅ Both models saved successfully!")
    
    return dialysis_model, ckd_model, scaler

if __name__ == '__main__':
    train_models()