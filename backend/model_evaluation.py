import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, precision_recall_curve
from imblearn.over_sampling import SMOTE
import xgboost as xgb
import matplotlib.pyplot as plt
import seaborn as sns

def evaluate_model_thoroughly():
    df = pd.read_csv('ckd_uci.csv')
    X = df[['Age', 'Creatinine_Level', 'BUN', 'Diabetes', 'Hypertension', 'GFR', 'Urine_Output']]
    y = df['Dialysis_Needed']
    
    print("🔍 THOROUGH MODEL EVALUATION")
    print("=" * 50)
    
    # Cross-validation with different metrics
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        random_state=42,
        scale_pos_weight=sum(y == 0) / sum(y == 1)
    )
    
    # Cross-validation scores
    cv_accuracy = cross_val_score(model, X_scaled, y, cv=5, scoring='accuracy')
    cv_precision = cross_val_score(model, X_scaled, y, cv=5, scoring='precision')
    cv_recall = cross_val_score(model, X_scaled, y, cv=5, scoring='recall')
    cv_f1 = cross_val_score(model, X_scaled, y, cv=5, scoring='f1')
    cv_auc = cross_val_score(model, X_scaled, y, cv=5, scoring='roc_auc')
    
    print(f"Cross-Validation Results (5-fold):")
    print(f"Accuracy:  {cv_accuracy.mean():.4f} (+/- {cv_accuracy.std() * 2:.4f})")
    print(f"Precision: {cv_precision.mean():.4f} (+/- {cv_precision.std() * 2:.4f})")
    print(f"Recall:    {cv_recall.mean():.4f} (+/- {cv_recall.std() * 2:.4f})")
    print(f"F1-Score:  {cv_f1.mean():.4f} (+/- {cv_f1.std() * 2:.4f})")
    print(f"ROC-AUC:   {cv_auc.mean():.4f} (+/- {cv_auc.std() * 2:.4f})")
    
    return cv_auc.mean()

if __name__ == '__main__':
    evaluate_model_thoroughly()