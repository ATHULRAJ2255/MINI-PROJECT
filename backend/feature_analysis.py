import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import xgboost as xgb
import joblib
import os
import numpy as np

def analyze_features():
    print("📈 Starting Feature Analysis...")
    
    # Create directory for plots
    os.makedirs('feature_analysis', exist_ok=True)
    
    # Load data
    df = pd.read_csv('ckd_uci.csv')
    print(f"Dataset loaded: {df.shape}")
    
    # Basic info
    print("\n📋 Dataset Info:")
    print(df.info())
    print(f"\n🎯 Target distribution:")
    print(df['Dialysis_Needed'].value_counts())
    
    # Correlation heatmap
    plt.figure(figsize=(12, 10))
    correlation_matrix = df.corr()
    mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
    
    sns.heatmap(correlation_matrix, 
                mask=mask,
                annot=True, 
                cmap='coolwarm', 
                center=0,
                square=True,
                fmt='.2f',
                cbar_kws={"shrink": .8})
    plt.title('Feature Correlation Heatmap', fontsize=16, pad=20)
    plt.tight_layout()
    plt.savefig('feature_analysis/correlation_heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Correlation heatmap saved")
    
    # Feature distributions by target
    features = ['Age', 'Creatinine_Level', 'BUN', 'GFR', 'Urine_Output']
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    axes = axes.ravel()
    
    for i, feature in enumerate(features):
        for target_val in [0, 1]:
            subset = df[df['Dialysis_Needed'] == target_val]
            axes[i].hist(subset[feature], 
                        alpha=0.7, 
                        label=f'Dialysis={target_val}',
                        bins=20,
                        density=True)
        axes[i].set_title(f'Distribution of {feature}', fontsize=12)
        axes[i].set_xlabel(feature)
        axes[i].set_ylabel('Density')
        axes[i].legend()
        axes[i].grid(True, alpha=0.3)
    
    # Remove empty subplot
    axes[5].set_visible(False)
    
    plt.tight_layout()
    plt.savefig('feature_analysis/feature_distributions.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Feature distributions saved")
    
    # Train model and get feature importance
    X = df[['Age', 'Creatinine_Level', 'BUN', 'Diabetes', 'Hypertension', 'GFR', 'Urine_Output']]
    y = df['Dialysis_Needed']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    
    model = xgb.XGBClassifier(random_state=42, n_estimators=100)
    model.fit(X_train_scaled, y_train)
    
    # Feature importance plot
    importance_df = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=True)
    
    plt.figure(figsize=(12, 8))
    plt.barh(importance_df['feature'], importance_df['importance'], color='skyblue')
    plt.xlabel('Feature Importance Score', fontsize=12)
    plt.ylabel('Features', fontsize=12)
    plt.title('XGBoost Feature Importance', fontsize=16, pad=20)
    plt.grid(True, alpha=0.3, axis='x')
    
    # Add value labels
    for i, v in enumerate(importance_df['importance']):
        plt.text(v + 0.01, i, f'{v:.3f}', va='center', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('feature_analysis/feature_importance.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Feature importance chart saved")
    
    # Box plots for key features - FIXED VERSION
    key_features = ['Creatinine_Level', 'GFR', 'BUN']
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    for i, feature in enumerate(key_features):
        data_to_plot = [df[df['Dialysis_Needed'] == 0][feature], 
                       df[df['Dialysis_Needed'] == 1][feature]]
        # FIXED: Use tick_labels instead of labels to avoid deprecation warning
        boxes = axes[i].boxplot(data_to_plot, tick_labels=['No Dialysis', 'Dialysis Needed'])
        axes[i].set_title(f'{feature} by Dialysis Need', fontsize=12)
        axes[i].set_ylabel(feature)
        axes[i].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('feature_analysis/boxplots_key_features.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Box plots saved")
    
    print("\n🎉 Feature analysis completed!")
    print("📁 Check the 'feature_analysis' folder for all plots")
    
    return importance_df

if __name__ == '__main__':
    analyze_features()