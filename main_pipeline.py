"""
Main Pipeline - Complete Peering Partner Recommendation System

Run this script to execute the complete pipeline:
1. Data Collection
2. Feature Engineering
3. Model Training
4. Generate Recommendations
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

from data_collector import DataCollector
from feature_engineering import FeatureEngineer
from model_training import PeeringRecommendationModel, train_and_evaluate_pipeline
from recommendation_engine import PeeringRecommendationEngine


def create_directories():
    """Create necessary directories"""
    directories = ['data', 'models', 'results', 'logs']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✓ Directories created")


def run_complete_pipeline():
    """Run the complete recommendation system pipeline"""
    
    print("="*70)
    print(" PEERING PARTNER RECOMMENDATION SYSTEM ")
    print(" Machine Learning Pipeline ")
    print("="*70)
    print()
    
    # Create directories
    create_directories()
    
    # ==================== STEP 1: DATA COLLECTION ====================
    print("\n" + "="*70)
    print(" STEP 1: DATA COLLECTION ")
    print("="*70)
    
    collector = DataCollector()
    networks_df, relationships_df = collector.collect_all_data()
    collector.save_data(networks_df, relationships_df)
    
    print(f"\n✓ Collected {len(networks_df)} networks")
    print(f"✓ Collected {len(relationships_df)} peering relationships")
    print(f"✓ Successful peerings: {relationships_df['successful_peering'].sum()} "
          f"({relationships_df['successful_peering'].mean()*100:.1f}%)")
    
    # ==================== STEP 2: FEATURE ENGINEERING ====================
    print("\n" + "="*70)
    print(" STEP 2: FEATURE ENGINEERING ")
    print("="*70)
    
    engineer = FeatureEngineer()
    featured_df = engineer.create_features(relationships_df, networks_df)
    X, feature_names = engineer.select_features(featured_df)
    X_scaled = engineer.scale_features(X, fit=True)
    y = featured_df['successful_peering']
    
    print(f"\n✓ Created {len(feature_names)} features")
    print(f"✓ Feature matrix shape: {X_scaled.shape}")
    print(f"✓ Class distribution: {(y==0).sum()} negative, {(y==1).sum()} positive")
    
    # ==================== STEP 3: MODEL TRAINING ====================
    print("\n" + "="*70)
    print(" STEP 3: MODEL TRAINING ")
    print("="*70)
    
    model = train_and_evaluate_pipeline(
        X_scaled, y,
        model_type='xgboost',
        test_size=0.15,
        val_size=0.15,
        n_estimators=200,
        max_depth=8,
        learning_rate=0.05,
        random_state=42
    )
    
    # Save model
    model_path = "models/peering_recommendation_model.pkl"
    model.save_model(model_path)
    print(f"\n✓ Model saved to {model_path}")
    
    # Generate visualizations
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.15, random_state=42
    )
    
    print("\n✓ Generating visualizations...")
    model.plot_feature_importance(top_n=15, save_path="results/feature_importance.png")
    model.plot_roc_curve(X_test, y_test, save_path="results/roc_curve.png")
    model.plot_confusion_matrix(X_test, y_test, save_path="results/confusion_matrix.png")
    
    # ==================== STEP 4: GENERATE RECOMMENDATIONS ====================
    print("\n" + "="*70)
    print(" STEP 4: GENERATE RECOMMENDATIONS ")
    print("="*70)
    
    engine = PeeringRecommendationEngine(model_path, feature_engineer=engineer)
    
    # Get recommendations for sample ASes
    sample_ases = networks_df['as_number'].head(5).tolist()
    
    all_recommendations = []
    
    for source_as in sample_ases:
        recommendations = engine.recommend_partners(
            source_as=source_as,
            candidate_networks=networks_df,
            networks_df=networks_df,
            top_k=5,
            min_confidence=0.5
        )
        
        if not recommendations.empty:
            recommendations['source_as'] = source_as
            all_recommendations.append(recommendations)
            
            print(f"\n✓ Top 5 recommendations for {source_as}:")
            print(recommendations[['target_as', 'confidence_score', 'network_type']].to_string(index=False))
    
    # Save all recommendations
    if all_recommendations:
        final_recommendations = pd.concat(all_recommendations, ignore_index=True)
        final_recommendations.to_csv("results/recommendations.csv", index=False)
        print(f"\n✓ All recommendations saved to results/recommendations.csv")
    
    # ==================== STEP 5: GENERATE REPORT ====================
    print("\n" + "="*70)
    print(" STEP 5: GENERATE REPORT ")
    print("="*70)
    
    report = generate_report(model.metrics, len(networks_df), len(relationships_df))
    
    with open("results/model_report.txt", "w") as f:
        f.write(report)
    
    print("\n✓ Report saved to results/model_report.txt")
    
    # ==================== PIPELINE COMPLETE ====================
    print("\n" + "="*70)
    print(" PIPELINE COMPLETE ")
    print("="*70)
    
    print("\n📊 Results Summary:")
    print(f"   • Networks analyzed: {len(networks_df)}")
    print(f"   • Relationships: {len(relationships_df)}")
    print(f"   • Model accuracy: {model.metrics.get('test_accuracy', 0):.3f}")
    print(f"   • Model F1-score: {model.metrics.get('test_f1', 0):.3f}")
    print(f"   • Recommendations generated: {len(all_recommendations) * 5}")
    
    print("\n📁 Output Files:")
    print("   • data/networks.csv")
    print("   • data/peering_relationships.csv")
    print("   • models/peering_recommendation_model.pkl")
    print("   • results/recommendations.csv")
    print("   • results/model_report.txt")
    print("   • results/feature_importance.png")
    print("   • results/roc_curve.png")
    print("   • results/confusion_matrix.png")
    
    print("\n✅ All done!")
    print("="*70)


def generate_report(metrics: dict, n_networks: int, n_relationships: int) -> str:
    """Generate a detailed report"""
    
    report = f"""
{'='*70}
PEERING PARTNER RECOMMENDATION SYSTEM - MODEL REPORT
{'='*70}

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

DATA SUMMARY
{'='*70}
Total Networks: {n_networks}
Total Peering Relationships: {n_relationships}

MODEL PERFORMANCE
{'='*70}
Training Metrics:
  - Accuracy:  {metrics.get('train_accuracy', 0):.4f}
  - Precision: {metrics.get('train_precision', 0):.4f}
  - Recall:    {metrics.get('train_recall', 0):.4f}
  - F1-Score:  {metrics.get('train_f1', 0):.4f}
  - ROC-AUC:   {metrics.get('train_roc_auc', 0):.4f}

Validation Metrics:
  - Accuracy:  {metrics.get('val_accuracy', 0):.4f}
  - Precision: {metrics.get('val_precision', 0):.4f}
  - Recall:    {metrics.get('val_recall', 0):.4f}
  - F1-Score:  {metrics.get('val_f1', 0):.4f}
  - ROC-AUC:   {metrics.get('val_roc_auc', 0):.4f}

Test Metrics:
  - Accuracy:  {metrics.get('test_accuracy', 0):.4f}
  - Precision: {metrics.get('test_precision', 0):.4f}
  - Recall:    {metrics.get('test_recall', 0):.4f}
  - F1-Score:  {metrics.get('test_f1', 0):.4f}
  - ROC-AUC:   {metrics.get('test_roc_auc', 0):.4f}

INTERPRETATION
{'='*70}
The model predicts successful peering relationships with:
  • {metrics.get('test_accuracy', 0)*100:.1f}% accuracy
  • {metrics.get('test_precision', 0)*100:.1f}% precision (how many recommended peers are actually good)
  • {metrics.get('test_recall', 0)*100:.1f}% recall (how many good peers are found)

RECOMMENDATIONS
{'='*70}
1. Use this model to screen potential peering partners
2. Focus on recommendations with confidence > 0.7 for best results
3. Consider diversity in partner selection (network type, geography)
4. Periodically retrain the model with new peering data
5. Validate recommendations with network engineers

{'='*70}
"""
    return report


if __name__ == "__main__":
    run_complete_pipeline()
