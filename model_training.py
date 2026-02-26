"""
Model Training Module for Peering Partner Recommendation System

This module trains machine learning models to predict successful peering relationships.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report,
    roc_curve, precision_recall_curve
)
import xgboost as xgb
import joblib
import os
from typing import Dict, Tuple, Any
import warnings
warnings.filterwarnings('ignore')


class PeeringRecommendationModel:
    """Machine Learning model for peering partner recommendations"""
    
    def __init__(self, model_type: str = 'xgboost'):
        """
        Initialize the model
        
        Args:
            model_type: Type of model ('xgboost', 'random_forest', 'gradient_boosting')
        """
        self.model_type = model_type
        self.model = None
        self.feature_importance = None
        self.metrics = {}
        
    def create_model(self, **kwargs) -> Any:
        """
        Create model based on model_type
        
        Args:
            **kwargs: Model-specific parameters
            
        Returns:
            Initialized model
        """
        if self.model_type == 'xgboost':
            return xgb.XGBClassifier(
                n_estimators=kwargs.get('n_estimators', 200),
                max_depth=kwargs.get('max_depth', 8),
                learning_rate=kwargs.get('learning_rate', 0.05),
                subsample=kwargs.get('subsample', 0.8),
                colsample_bytree=kwargs.get('colsample_bytree', 0.8),
                min_child_weight=kwargs.get('min_child_weight', 3),
                random_state=kwargs.get('random_state', 42),
                eval_metric='logloss',
                use_label_encoder=False
            )
        
        elif self.model_type == 'random_forest':
            return RandomForestClassifier(
                n_estimators=kwargs.get('n_estimators', 200),
                max_depth=kwargs.get('max_depth', 15),
                min_samples_split=kwargs.get('min_samples_split', 10),
                min_samples_leaf=kwargs.get('min_samples_leaf', 4),
                random_state=kwargs.get('random_state', 42),
                n_jobs=-1
            )
        
        elif self.model_type == 'gradient_boosting':
            return GradientBoostingClassifier(
                n_estimators=kwargs.get('n_estimators', 200),
                max_depth=kwargs.get('max_depth', 8),
                learning_rate=kwargs.get('learning_rate', 0.05),
                subsample=kwargs.get('subsample', 0.8),
                random_state=kwargs.get('random_state', 42)
            )
        
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def train(self, X_train: pd.DataFrame, y_train: pd.Series,
              X_val: pd.DataFrame = None, y_val: pd.Series = None,
              **kwargs) -> Dict[str, float]:
        """
        Train the model
        
        Args:
            X_train: Training features
            y_train: Training labels
            X_val: Validation features (optional)
            y_val: Validation labels (optional)
            **kwargs: Model parameters
            
        Returns:
            Dictionary of training metrics
        """
        print(f"Training {self.model_type} model...")
        
        # Create model
        self.model = self.create_model(**kwargs)
        
        # Train with early stopping if using XGBoost and validation set provided
        if self.model_type == 'xgboost' and X_val is not None:
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                early_stopping_rounds=20,
                verbose=False
            )
        else:
            self.model.fit(X_train, y_train)
        
        # Calculate training metrics
        y_train_pred = self.model.predict(X_train)
        y_train_proba = self.model.predict_proba(X_train)[:, 1]
        
        train_metrics = {
            'train_accuracy': accuracy_score(y_train, y_train_pred),
            'train_precision': precision_score(y_train, y_train_pred),
            'train_recall': recall_score(y_train, y_train_pred),
            'train_f1': f1_score(y_train, y_train_pred),
            'train_roc_auc': roc_auc_score(y_train, y_train_proba)
        }
        
        # Validation metrics if provided
        if X_val is not None:
            y_val_pred = self.model.predict(X_val)
            y_val_proba = self.model.predict_proba(X_val)[:, 1]
            
            val_metrics = {
                'val_accuracy': accuracy_score(y_val, y_val_pred),
                'val_precision': precision_score(y_val, y_val_pred),
                'val_recall': recall_score(y_val, y_val_pred),
                'val_f1': f1_score(y_val, y_val_pred),
                'val_roc_auc': roc_auc_score(y_val, y_val_proba)
            }
            train_metrics.update(val_metrics)
        
        self.metrics = train_metrics
        
        # Calculate feature importance
        if hasattr(self.model, 'feature_importances_'):
            self.feature_importance = pd.DataFrame({
                'feature': X_train.columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
        
        print("Training complete!")
        return train_metrics
    
    def evaluate(self, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, float]:
        """
        Evaluate model on test set
        
        Args:
            X_test: Test features
            y_test: Test labels
            
        Returns:
            Dictionary of test metrics
        """
        if self.model is None:
            raise ValueError("Model not trained yet!")
        
        print("Evaluating model...")
        
        # Predictions
        y_pred = self.model.predict(X_test)
        y_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        test_metrics = {
            'test_accuracy': accuracy_score(y_test, y_pred),
            'test_precision': precision_score(y_test, y_pred),
            'test_recall': recall_score(y_test, y_pred),
            'test_f1': f1_score(y_test, y_pred),
            'test_roc_auc': roc_auc_score(y_test, y_proba)
        }
        
        self.metrics.update(test_metrics)
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        
        # Classification report
        report = classification_report(y_test, y_pred)
        
        print("\n=== Test Results ===")
        print(f"Accuracy:  {test_metrics['test_accuracy']:.4f}")
        print(f"Precision: {test_metrics['test_precision']:.4f}")
        print(f"Recall:    {test_metrics['test_recall']:.4f}")
        print(f"F1 Score:  {test_metrics['test_f1']:.4f}")
        print(f"ROC AUC:   {test_metrics['test_roc_auc']:.4f}")
        print(f"\n{report}")
        
        return test_metrics
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Make predictions"""
        if self.model is None:
            raise ValueError("Model not trained yet!")
        return self.model.predict(X)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict probabilities"""
        if self.model is None:
            raise ValueError("Model not trained yet!")
        return self.model.predict_proba(X)[:, 1]
    
    def plot_feature_importance(self, top_n: int = 20, save_path: str = None):
        """
        Plot feature importance
        
        Args:
            top_n: Number of top features to show
            save_path: Path to save plot (optional)
        """
        if self.feature_importance is None:
            print("Feature importance not available")
            return
        
        plt.figure(figsize=(10, 8))
        top_features = self.feature_importance.head(top_n)
        
        sns.barplot(x='importance', y='feature', data=top_features)
        plt.title(f'Top {top_n} Feature Importances - {self.model_type}')
        plt.xlabel('Importance')
        plt.ylabel('Feature')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Feature importance plot saved to {save_path}")
        
        plt.show()
    
    def plot_roc_curve(self, X_test: pd.DataFrame, y_test: pd.Series, 
                      save_path: str = None):
        """
        Plot ROC curve
        
        Args:
            X_test: Test features
            y_test: Test labels
            save_path: Path to save plot (optional)
        """
        y_proba = self.predict_proba(X_test)
        fpr, tpr, _ = roc_curve(y_test, y_proba)
        roc_auc = roc_auc_score(y_test, y_proba)
        
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, label=f'ROC curve (AUC = {roc_auc:.3f})')
        plt.plot([0, 1], [0, 1], 'k--', label='Random')
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title(f'ROC Curve - {self.model_type}')
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"ROC curve saved to {save_path}")
        
        plt.show()
    
    def plot_confusion_matrix(self, X_test: pd.DataFrame, y_test: pd.Series,
                             save_path: str = None):
        """
        Plot confusion matrix
        
        Args:
            X_test: Test features
            y_test: Test labels
            save_path: Path to save plot (optional)
        """
        y_pred = self.predict(X_test)
        cm = confusion_matrix(y_test, y_pred)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=['Not Successful', 'Successful'],
                   yticklabels=['Not Successful', 'Successful'])
        plt.title(f'Confusion Matrix - {self.model_type}')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Confusion matrix saved to {save_path}")
        
        plt.show()
    
    def save_model(self, filepath: str):
        """Save trained model to file"""
        if self.model is None:
            raise ValueError("No model to save!")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'model_type': self.model_type,
            'feature_importance': self.feature_importance,
            'metrics': self.metrics
        }, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load trained model from file"""
        data = joblib.load(filepath)
        self.model = data['model']
        self.model_type = data['model_type']
        self.feature_importance = data.get('feature_importance')
        self.metrics = data.get('metrics', {})
        print(f"Model loaded from {filepath}")


def train_and_evaluate_pipeline(X: pd.DataFrame, y: pd.Series,
                                model_type: str = 'xgboost',
                                test_size: float = 0.15,
                                val_size: float = 0.15,
                                **model_params) -> PeeringRecommendationModel:
    """
    Complete training and evaluation pipeline
    
    Args:
        X: Features
        y: Labels
        model_type: Type of model to train
        test_size: Test set size ratio
        val_size: Validation set size ratio
        **model_params: Model-specific parameters
        
    Returns:
        Trained model
    """
    # Split data
    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=y
    )
    
    val_ratio = val_size / (1 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp, test_size=val_ratio, random_state=42, stratify=y_temp
    )
    
    print(f"Training set: {len(X_train)} samples")
    print(f"Validation set: {len(X_val)} samples")
    print(f"Test set: {len(X_test)} samples")
    print(f"Positive class ratio: {y_train.mean():.3f}")
    
    # Create and train model
    model = PeeringRecommendationModel(model_type=model_type)
    model.train(X_train, y_train, X_val, y_val, **model_params)
    
    # Evaluate on test set
    model.evaluate(X_test, y_test)
    
    return model


if __name__ == "__main__":
    # Example usage
    from data_collector import DataCollector
    from feature_engineering import FeatureEngineer
    
    print("=== Peering Partner Recommendation - Model Training ===\n")
    
    # Collect data
    collector = DataCollector()
    networks_df, relationships_df = collector.collect_all_data()
    
    # Engineer features
    engineer = FeatureEngineer()
    featured_df = engineer.create_features(relationships_df, networks_df)
    X, feature_names = engineer.select_features(featured_df)
    X_scaled = engineer.scale_features(X, fit=True)
    
    # Get labels
    y = featured_df['successful_peering']
    
    print(f"\nFeature matrix shape: {X_scaled.shape}")
    print(f"Number of features: {len(feature_names)}")
    print(f"Positive class ratio: {y.mean():.3f}\n")
    
    # Train model
    model = train_and_evaluate_pipeline(
        X_scaled, y,
        model_type='xgboost',
        n_estimators=200,
        max_depth=8,
        learning_rate=0.05
    )
    
    # Visualizations
    print("\n=== Generating Visualizations ===")
    
    # Split data for visualization
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.15, random_state=42
    )
    
    # Feature importance
    model.plot_feature_importance(top_n=15, save_path="results/feature_importance.png")
    
    # ROC curve
    model.plot_roc_curve(X_test, y_test, save_path="results/roc_curve.png")
    
    # Confusion matrix
    model.plot_confusion_matrix(X_test, y_test, save_path="results/confusion_matrix.png")
    
    # Save model
    model.save_model("models/peering_recommendation_model.pkl")
    
    print("\n=== Training Pipeline Complete ===")
