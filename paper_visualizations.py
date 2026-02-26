"""
Enhanced Visualization Module
Creates publication-quality visualizations for the paper
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve, auc, precision_recall_curve, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

# Set style for publication
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

class PaperVisualizations:
    """Create publication-quality visualizations"""
    
    @staticmethod
    def plot_algorithm_comparison(results_dict, save_path=None):
        """
        Compare performance of all 3 algorithms
        results_dict: {'algorithm_name': {'accuracy': 0.96, 'f1': 0.97, ...}}
        """
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Machine Learning Algorithms Comparison', fontsize=16, fontweight='bold')
        
        metrics = ['accuracy', 'precision', 'recall', 'f1_score']
        metric_titles = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
        
        for idx, (ax, metric, title) in enumerate(zip(axes.flat, metrics, metric_titles)):
            algorithms = list(results_dict.keys())
            values = [results_dict[algo].get(metric, 0) for algo in algorithms]
            
            bars = ax.bar(algorithms, values, color=['#FF6B6B', '#4ECDC4', '#45B7D1'], 
                          edgecolor='black', linewidth=1.5)
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.3f}',
                       ha='center', va='bottom', fontweight='bold')
            
            ax.set_ylabel(title, fontweight='bold')
            ax.set_ylim(0.85, 1.0)
            ax.grid(axis='y', alpha=0.3)
            
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Algorithm comparison saved to {save_path}")
        plt.show()
    
    @staticmethod
    def plot_roc_comparison(y_test, y_pred_proba_dict, save_path=None):
        """
        Plot ROC curves for multiple algorithms
        y_pred_proba_dict: {'algorithm_name': probabilities}
        """
        plt.figure(figsize=(10, 8))
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
        
        for (algo_name, y_proba), color in zip(y_pred_proba_dict.items(), colors):
            fpr, tpr, _ = roc_curve(y_test, y_proba)
            roc_auc = auc(fpr, tpr)
            
            plt.plot(fpr, tpr, label=f'{algo_name} (AUC = {roc_auc:.3f})',
                    linewidth=2.5, color=color)
        
        # Diagonal reference line
        plt.plot([0, 1], [0, 1], 'k--', linewidth=2, label='Random Classifier')
        
        plt.xlabel('False Positive Rate', fontweight='bold', fontsize=12)
        plt.ylabel('True Positive Rate', fontweight='bold', fontsize=12)
        plt.title('ROC Curves - Algorithm Comparison', fontweight='bold', fontsize=14)
        plt.legend(loc='lower right', fontsize=11)
        plt.grid(alpha=0.3)
        plt.xlim([-0.02, 1.02])
        plt.ylim([-0.02, 1.02])
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"ROC comparison saved to {save_path}")
        plt.show()
    
    @staticmethod
    def plot_precision_recall(y_test, y_pred_proba_dict, save_path=None):
        """
        Plot Precision-Recall curves for multiple algorithms
        """
        plt.figure(figsize=(10, 8))
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
        
        for (algo_name, y_proba), color in zip(y_pred_proba_dict.items(), colors):
            precision, recall, _ = precision_recall_curve(y_test, y_proba)
            pr_auc = auc(recall, precision)
            
            plt.plot(recall, precision, label=f'{algo_name} (AUC = {pr_auc:.3f})',
                    linewidth=2.5, color=color)
        
        plt.xlabel('Recall', fontweight='bold', fontsize=12)
        plt.ylabel('Precision', fontweight='bold', fontsize=12)
        plt.title('Precision-Recall Curves - Algorithm Comparison', fontweight='bold', fontsize=14)
        plt.legend(loc='best', fontsize=11)
        plt.grid(alpha=0.3)
        plt.xlim([-0.02, 1.02])
        plt.ylim([-0.02, 1.02])
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Precision-Recall comparison saved to {save_path}")
        plt.show()
    
    @staticmethod
    def plot_confusion_matrices(y_test, y_pred_dict, save_path=None):
        """
        Plot confusion matrices for all algorithms
        y_pred_dict: {'algorithm_name': predictions}
        """
        fig, axes = plt.subplots(1, 3, figsize=(16, 4))
        fig.suptitle('Confusion Matrices - Algorithm Comparison', fontsize=14, fontweight='bold')
        
        for ax, (algo_name, y_pred) in zip(axes, y_pred_dict.items()):
            cm = confusion_matrix(y_test, y_pred)
            
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
                       cbar_kws={'label': 'Count'},
                       xticklabels=['Failed', 'Success'],
                       yticklabels=['Failed', 'Success'],
                       annot_kws={'fontsize': 12, 'fontweight': 'bold'})
            
            ax.set_title(f'{algo_name}', fontweight='bold', fontsize=12)
            ax.set_ylabel('True Label', fontweight='bold')
            ax.set_xlabel('Predicted Label', fontweight='bold')
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Confusion matrices saved to {save_path}")
        plt.show()
    
    @staticmethod
    def plot_feature_importance_comparative(importance_dict, save_path=None):
        """
        Plot feature importance for top features across algorithms
        importance_dict: {'algorithm': DataFrame with 'feature' and 'importance' columns}
        """
        # Get top 15 features from XGBoost
        top_features = importance_dict['XGBoost'].head(15)['feature'].tolist()
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        x = np.arange(len(top_features))
        width = 0.25
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
        
        for idx, (algo, color) in enumerate(zip(importance_dict.keys(), colors)):
            importance_vals = []
            for feature in top_features:
                val = importance_dict[algo][importance_dict[algo]['feature'] == feature]['importance']
                importance_vals.append(val.values[0] if len(val) > 0 else 0)
            
            ax.barh([i + idx*width for i in x], importance_vals, width, 
                   label=algo, color=color, edgecolor='black', linewidth=1)
        
        ax.set_yticks([i + width for i in x])
        ax.set_yticklabels(top_features, fontsize=10)
        ax.set_xlabel('Feature Importance', fontweight='bold', fontsize=12)
        ax.set_title('Top 15 Feature Importance - Algorithm Comparison', 
                    fontweight='bold', fontsize=14)
        ax.legend(fontsize=11)
        ax.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Feature importance comparison saved to {save_path}")
        plt.show()
    
    @staticmethod
    def plot_learning_curves(train_scores, val_scores, save_path=None):
        """
        Plot learning curves showing train vs validation performance
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        train_mean = np.mean(train_scores, axis=1)
        train_std = np.std(train_scores, axis=1)
        val_mean = np.mean(val_scores, axis=1)
        val_std = np.std(val_scores, axis=1)
        
        train_sizes = np.arange(1, len(train_mean) + 1)
        
        ax.fill_between(train_sizes, train_mean - train_std, 
                       train_mean + train_std, alpha=0.2, color='#FF6B6B')
        ax.plot(train_sizes, train_mean, 'o-', color='#FF6B6B', 
               linewidth=2.5, markersize=6, label='Training Score')
        
        ax.fill_between(train_sizes, val_mean - val_std, 
                       val_mean + val_std, alpha=0.2, color='#4ECDC4')
        ax.plot(train_sizes, val_mean, 's-', color='#4ECDC4', 
               linewidth=2.5, markersize=6, label='Validation Score')
        
        ax.set_xlabel('Training Set Size', fontweight='bold', fontsize=12)
        ax.set_ylabel('Score', fontweight='bold', fontsize=12)
        ax.set_title('Learning Curves - XGBoost Model', fontweight='bold', fontsize=14)
        ax.legend(fontsize=11)
        ax.grid(alpha=0.3)
        ax.set_ylim([0.85, 1.0])
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Learning curves saved to {save_path}")
        plt.show()
    
    @staticmethod
    def plot_recommendation_score_distribution(recommendations_df, save_path=None):
        """
        Plot distribution of recommendation confidence scores
        """
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Histogram
        axes[0].hist(recommendations_df['confidence_score'], bins=30, 
                    color='#4ECDC4', edgecolor='black', linewidth=1.5)
        axes[0].set_xlabel('Confidence Score', fontweight='bold', fontsize=12)
        axes[0].set_ylabel('Frequency', fontweight='bold', fontsize=12)
        axes[0].set_title('Distribution of Recommendation Scores', 
                         fontweight='bold', fontsize=12)
        axes[0].grid(axis='y', alpha=0.3)
        
        # Box plot
        axes[1].boxplot(recommendations_df['confidence_score'], 
                       patch_artist=True,
                       boxprops=dict(facecolor='#4ECDC4', alpha=0.7),
                       medianprops=dict(color='red', linewidth=2))
        axes[1].set_ylabel('Confidence Score', fontweight='bold', fontsize=12)
        axes[1].set_title('Recommendation Score Box Plot', 
                         fontweight='bold', fontsize=12)
        axes[1].grid(axis='y', alpha=0.3)
        axes[1].set_xticklabels(['All Recommendations'])
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Score distribution saved to {save_path}")
        plt.show()
    
    @staticmethod
    def plot_feature_analysis(feature_importance_df, save_path=None):
        """
        Plot feature categories and their importance
        """
        # Define feature categories
        categories = {
            'AS Degree': ['as_degree_source', 'as_degree_target', 'degree_ratio'],
            'Rank': ['as_rank_source', 'as_rank_target', 'rank_ratio'],
            'Traffic': ['avg_traffic_volume_source', 'avg_traffic_volume_target', 'traffic_ratio'],
            'Geographic': ['same_location', 'same_region', 'distance_bins'],
            'Policy': ['policy_compatibility_open', 'policy_compatibility_selective'],
            'Performance': ['latency_source', 'latency_target', 'packet_loss_combined']
        }
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        category_importance = {}
        for category, features in categories.items():
            total = feature_importance_df[
                feature_importance_df['feature'].isin(features)
            ]['importance'].sum()
            category_importance[category] = total
        
        categories_list = list(category_importance.keys())
        importance_list = list(category_importance.values())
        
        bars = ax.barh(categories_list, importance_list, 
                      color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', 
                            '#98D8C8', '#F7DC6F'],
                      edgecolor='black', linewidth=1.5)
        
        # Add value labels
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2.,
                   f'{width:.3f}', ha='left', va='center', fontweight='bold')
        
        ax.set_xlabel('Total Importance', fontweight='bold', fontsize=12)
        ax.set_title('Feature Importance by Category', fontweight='bold', fontsize=14)
        ax.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Feature analysis saved to {save_path}")
        plt.show()
