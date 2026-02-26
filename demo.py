"""
Quick Demo Script - Peering Partner Recommendation System

This script demonstrates the key functionality of the system.
Perfect for presentations and quick tests.
"""

import warnings
warnings.filterwarnings('ignore')

from data_collector import DataCollector
from feature_engineering import FeatureEngineer
from model_training import train_and_evaluate_pipeline
from recommendation_engine import PeeringRecommendationEngine
import os


def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f" {title} ")
    print("="*70 + "\n")


def demo():
    """Run a quick demonstration of the system"""
    
    print_section("PEERING PARTNER RECOMMENDATION DEMO")
    
    # Create output directories
    os.makedirs("models", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    
    # ============ STEP 1: Generate Sample Data ============
    print_section("Step 1: Generate Sample Network Data")
    
    collector = DataCollector()
    networks_df, relationships_df = collector.collect_all_data()
    
    print(f"✓ Generated {len(networks_df)} networks")
    print(f"✓ Generated {len(relationships_df)} peering relationships")
    print(f"✓ Success rate: {relationships_df['successful_peering'].mean()*100:.1f}%")
    
    print("\nSample Networks:")
    print(networks_df[['as_number', 'network_type', 'peering_policy', 
                       'as_degree', 'geographic_location']].head(10).to_string(index=False))
    
    # ============ STEP 2: Feature Engineering ============
    print_section("Step 2: Feature Engineering")
    
    engineer = FeatureEngineer()
    featured_df = engineer.create_features(relationships_df, networks_df)
    X, feature_names = engineer.select_features(featured_df)
    X_scaled = engineer.scale_features(X, fit=True)
    y = featured_df['successful_peering']
    
    print(f"✓ Created {len(feature_names)} features")
    print(f"✓ Feature matrix shape: {X_scaled.shape}")
    
    print("\nTop 10 Features:")
    for i, feature in enumerate(feature_names[:10], 1):
        print(f"  {i}. {feature}")
    
    # ============ STEP 3: Train Model ============
    print_section("Step 3: Train Machine Learning Model")
    
    print("Training XGBoost classifier...")
    model = train_and_evaluate_pipeline(
        X_scaled, y,
        model_type='xgboost',
        test_size=0.15,
        val_size=0.15,
        n_estimators=100,  # Reduced for faster demo
        max_depth=6,
        learning_rate=0.1
    )
    
    model.save_model("models/demo_model.pkl")
    
    # ============ STEP 4: Generate Recommendations ============
    print_section("Step 4: Generate Recommendations")
    
    engine = PeeringRecommendationEngine(
        "models/demo_model.pkl",
        feature_engineer=engineer
    )
    
    # Select a random source AS
    source_as = networks_df['as_number'].iloc[0]
    source_info = networks_df[networks_df['as_number'] == source_as].iloc[0]
    
    print(f"Source Network: {source_as}")
    print(f"  Type: {source_info['network_type']}")
    print(f"  Location: {source_info['geographic_location']}")
    print(f"  Policy: {source_info['peering_policy']}")
    print(f"  Degree: {source_info['as_degree']}")
    
    print(f"\nFinding top peering partners for {source_as}...\n")
    
    recommendations = engine.recommend_partners(
        source_as=source_as,
        candidate_networks=networks_df,
        networks_df=networks_df,
        top_k=5,
        min_confidence=0.3
    )
    
    if not recommendations.empty:
        print("Top 5 Recommended Peering Partners:")
        print("-" * 70)
        
        for idx, row in recommendations.iterrows():
            print(f"\nRank {idx + 1}: {row['target_as']}")
            print(f"  Confidence Score: {row['confidence_score']:.3f} ({row['confidence_score']*100:.1f}%)")
            print(f"  Network Type: {row['network_type']}")
            print(f"  Location: {row['geographic_location']}")
            print(f"  Policy: {row['peering_policy']}")
            print(f"  Degree: {row['as_degree']}")
        
        # ============ STEP 5: Explain Top Recommendation ============
        print_section("Step 5: Explain Top Recommendation")
        
        top_target = recommendations.iloc[0]['target_as']
        explanation = engine.explain_recommendation(
            source_as=source_as,
            target_as=top_target,
            networks_df=networks_df
        )
        
        print(f"Why is {top_target} recommended for {source_as}?")
        print("-" * 70)
        print(f"\n✓ Confidence Score: {explanation['confidence_score']:.3f}")
        print(f"✓ Recommendation: {explanation['recommendation']}")
        print(f"✓ Policy Compatibility: {explanation['policy_compatibility']:.2f}")
        print(f"✓ Geographic Proximity: {explanation['geographic_proximity']}")
        
        print("\n✓ Key Factors:")
        for factor in explanation['key_factors']:
            print(f"  • {factor}")
    else:
        print("No recommendations found with the specified criteria.")
    
    # ============ STEP 6: Diversity Recommendations ============
    print_section("Step 6: Diversity-Aware Recommendations")
    
    print(f"Generating diverse recommendations for {source_as}...\n")
    
    diverse_recs = engine.recommend_with_diversity(
        source_as=source_as,
        candidate_networks=networks_df,
        networks_df=networks_df,
        top_k=5,
        diversity_factor=0.4
    )
    
    if not diverse_recs.empty:
        print("Diverse Peering Partners:")
        print("-" * 70)
        
        # Show diversity
        print(f"\nNetwork Types: {diverse_recs['network_type'].nunique()} different types")
        print(f"Locations: {diverse_recs['geographic_location'].nunique()} different locations")
        
        print("\nRecommendations:")
        for idx, row in diverse_recs.iterrows():
            print(f"  {idx + 1}. {row['target_as']} - "
                  f"{row['network_type']} - "
                  f"{row['geographic_location']} - "
                  f"Score: {row['confidence_score']:.3f}")
    
    # ============ Summary ============
    print_section("Demo Complete!")
    
    print("Summary:")
    print(f"  ✓ Networks analyzed: {len(networks_df)}")
    print(f"  ✓ Relationships studied: {len(relationships_df)}")
    print(f"  ✓ Model accuracy: {model.metrics.get('test_accuracy', 0):.3f}")
    print(f"  ✓ Model F1-score: {model.metrics.get('test_f1', 0):.3f}")
    print(f"  ✓ Recommendations generated: {len(recommendations)}")
    
    print("\n" + "="*70)
    print(" Thank you for trying the Peering Partner Recommendation System! ")
    print("="*70)
    
    print("\nNext Steps:")
    print("  1. Run the full pipeline: python main_pipeline.py")
    print("  2. Explore the generated visualizations in results/")
    print("  3. Read the README.md for detailed documentation")
    print("  4. Customize config.yaml for your specific needs")
    print("  5. Integrate with real network data sources\n")


if __name__ == "__main__":
    demo()
