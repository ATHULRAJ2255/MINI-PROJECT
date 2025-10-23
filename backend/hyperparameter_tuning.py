import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score
from imblearn.over_sampling import SMOTE  # Add this
import xgboost as xgb
import joblib
import os

def tune_hyperparameters():
    print("🚀 Starting Hyperparameter Tuning with Class Balance...")
    
    # Load and preprocess data
    df = pd.read_csv('ckd_uci.csv')
    X = df[['Age', 'Creatinine_Level', 'BUN', 'Diabetes', 'Hypertension', 'GFR', 'Urine_Output']]
    y = df['Dialysis_Needed']
    
    print(f"Dataset shape: {X.shape}")
    print(f"Target distribution: {y.value_counts().to_dict()}")
    print(f"Imbalance ratio: {sum(y == 0) / sum(y == 1):.1f}:1")
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Handle class imbalance with SMOTE
    print("🔄 Applying SMOTE for class balance...")
    smote = SMOTE(random_state=42)
    X_train_balanced, y_train_balanced = smote.fit_resample(X_train_scaled, y_train)
    
    # Define parameter grid
    param_grid = {
        'n_estimators': [50, 100, 200],
        'max_depth': [3, 6, 9],
        'learning_rate': [0.01, 0.1, 0.2],
        'subsample': [0.8, 1.0],
    }
    
    # Initialize XGBoost with class weight
    xgb_model = xgb.XGBClassifier(
        random_state=42, 
        eval_metric='logloss',
        scale_pos_weight=sum(y == 0) / sum(y == 1)  # Handle imbalance
    )
    
    # Perform Grid Search
    print("🔍 Performing Grid Search...")
    grid_search = GridSearchCV(
        estimator=xgb_model,
        param_grid=param_grid,
        cv=5,
        scoring='roc_auc',  # Use ROC-AUC for imbalanced data
        n_jobs=-1,
        verbose=1
    )
    
    grid_search.fit(X_train_balanced, y_train_balanced)
    
    # Best parameters and score
    print(f"\n✅ Tuning Complete!")
    print(f"Best Parameters: {grid_search.best_params_}")
    print(f"Best Cross-Validation Score (ROC-AUC): {grid_search.best_score_:.4f}")
    
    # Evaluate best model
    best_model = grid_search.best_estimator_
    y_pred = best_model.predict(X_test_scaled)
    y_pred_proba = best_model.predict_proba(X_test_scaled)[:, 1]
    
    test_accuracy = accuracy_score(y_test, y_pred)
    test_auc = roc_auc_score(y_test, y_pred_proba)
    
    print(f"\n📊 Final Model Performance:")
    print(f"Test Accuracy: {test_accuracy:.4f}")
    print(f"Test ROC-AUC: {test_auc:.4f}")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['No Dialysis', 'Dialysis Needed']))
    
    # Save the best model
    os.makedirs('trained_model', exist_ok=True)
    joblib.dump(best_model, 'trained_model/xgboost_tuned_model.pkl')
    joblib.dump(scaler, 'trained_model/scaler.pkl')
    
    print("💾 Tuned model saved successfully!")
    
    return best_model, grid_search.best_params_

if __name__ == '__main__':
    tune_hyperparameters()