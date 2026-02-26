"""
Recommendation Engine for Peering Partner Recommendations

This module provides recommendations for potential peering partners.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Any
import joblib
from data_collector import DataCollector
from feature_engineering import FeatureEngineer


class PeeringRecommendationEngine:
    """Engine for generating peering partner recommendations"""
    
    def __init__(self, model_path: str, feature_engineer: FeatureEngineer = None):
        """
        Initialize recommendation engine
        
        Args:
            model_path: Path to trained model file
            feature_engineer: FeatureEngineer instance (optional)
        """
        self.load_model(model_path)
        self.feature_engineer = feature_engineer or FeatureEngineer()
        
    def load_model(self, model_path: str):
        """Load trained model"""
        model_data = joblib.load(model_path)
        self.model = model_data['model']
        print(f"Model loaded from {model_path}")
    
    def recommend_partners(self, source_as: str, 
                          candidate_networks: pd.DataFrame,
                          networks_df: pd.DataFrame,
                          top_k: int = 10,
                          min_confidence: float = 0.5) -> pd.DataFrame:
        """
        Recommend top peering partners for a given source AS
        
        Args:
            source_as: Source AS number (e.g., "AS64512")
            candidate_networks: DataFrame with potential partner networks
            networks_df: DataFrame with all network characteristics
            top_k: Number of recommendations to return
            min_confidence: Minimum confidence threshold
            
        Returns:
            DataFrame with recommended partners and scores
        """
        # Get source network info
        source_info = networks_df[networks_df['as_number'] == source_as]
        if source_info.empty:
            raise ValueError(f"Source AS {source_as} not found")
        
        # Create candidate relationships
        candidates = []
        for _, candidate in candidate_networks.iterrows():
            if candidate['as_number'] == source_as:
                continue  # Skip self
            
            relationship = {
                'source_as': source_as,
                'target_as': candidate['as_number'],
                'source_degree': source_info.iloc[0]['as_degree'],
                'target_degree': candidate['as_degree'],
                'geographic_distance': self._calculate_distance(
                    source_info.iloc[0]['geographic_location'],
                    candidate['geographic_location']
                ),
                'policy_compatibility': self._check_policy_compat(
                    source_info.iloc[0]['peering_policy'],
                    candidate['peering_policy']
                ),
                'common_neighbors': np.random.randint(0, 50),  # Placeholder
                'successful_peering': 0  # Placeholder
            }
            candidates.append(relationship)
        
        if not candidates:
            return pd.DataFrame()
        
        candidates_df = pd.DataFrame(candidates)
        
        # Engineer features
        featured_df = self.feature_engineer.create_features(candidates_df, networks_df)
        X, _ = self.feature_engineer.select_features(featured_df)
        X_scaled = self.feature_engineer.scale_features(X, fit=False)
        
        # Get predictions
        probabilities = self.model.predict_proba(X_scaled)[:, 1]
        
        # Create recommendations DataFrame
        recommendations = pd.DataFrame({
            'target_as': candidates_df['target_as'],
            'confidence_score': probabilities
        })
        
        # Add network information
        recommendations = recommendations.merge(
            networks_df[['as_number', 'network_type', 'peering_policy', 
                        'geographic_location', 'as_degree']],
            left_on='target_as',
            right_on='as_number',
            how='left'
        ).drop('as_number', axis=1)
        
        # Filter by minimum confidence
        recommendations = recommendations[
            recommendations['confidence_score'] >= min_confidence
        ]
        
        # Sort and return top K
        recommendations = recommendations.sort_values(
            'confidence_score', 
            ascending=False
        ).head(top_k)
        
        return recommendations.reset_index(drop=True)
    
    def recommend_with_diversity(self, source_as: str,
                                 candidate_networks: pd.DataFrame,
                                 networks_df: pd.DataFrame,
                                 top_k: int = 10,
                                 diversity_factor: float = 0.3) -> pd.DataFrame:
        """
        Recommend partners with diversity consideration
        
        Args:
            source_as: Source AS number
            candidate_networks: DataFrame with potential partners
            networks_df: DataFrame with all network characteristics
            top_k: Number of recommendations
            diversity_factor: Weight for diversity (0-1)
            
        Returns:
            DataFrame with diverse recommendations
        """
        # Get initial recommendations
        base_recommendations = self.recommend_partners(
            source_as, candidate_networks, networks_df, 
            top_k=top_k*3, min_confidence=0.3
        )
        
        if base_recommendations.empty:
            return base_recommendations
        
        # Diversify by network type and location
        selected = []
        remaining = base_recommendations.copy()
        
        while len(selected) < top_k and not remaining.empty:
            if not selected:
                # First selection: highest confidence
                best_idx = remaining['confidence_score'].idxmax()
                selected.append(remaining.loc[best_idx])
                remaining = remaining.drop(best_idx)
            else:
                # Balance confidence and diversity
                selected_df = pd.DataFrame(selected)
                
                # Calculate diversity scores
                diversity_scores = []
                for idx, row in remaining.iterrows():
                    # Type diversity
                    type_diversity = (
                        selected_df['network_type'] != row['network_type']
                    ).mean()
                    
                    # Location diversity
                    loc_diversity = (
                        selected_df['geographic_location'] != row['geographic_location']
                    ).mean()
                    
                    diversity = (type_diversity + loc_diversity) / 2
                    diversity_scores.append(diversity)
                
                remaining['diversity_score'] = diversity_scores
                
                # Combined score
                remaining['combined_score'] = (
                    (1 - diversity_factor) * remaining['confidence_score'] +
                    diversity_factor * remaining['diversity_score']
                )
                
                # Select best
                best_idx = remaining['combined_score'].idxmax()
                selected.append(remaining.loc[best_idx])
                remaining = remaining.drop(best_idx)
        
        result = pd.DataFrame(selected).drop(
            ['diversity_score', 'combined_score'], 
            axis=1, 
            errors='ignore'
        )
        
        return result.reset_index(drop=True)
    
    def explain_recommendation(self, source_as: str, target_as: str,
                              networks_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Explain why a particular peering relationship is recommended
        
        Args:
            source_as: Source AS number
            target_as: Target AS number
            networks_df: DataFrame with network information
            
        Returns:
            Dictionary with explanation details
        """
        # Create single relationship
        source_info = networks_df[networks_df['as_number'] == source_as].iloc[0]
        target_info = networks_df[networks_df['as_number'] == target_as].iloc[0]
        
        relationship = pd.DataFrame([{
            'source_as': source_as,
            'target_as': target_as,
            'source_degree': source_info['as_degree'],
            'target_degree': target_info['as_degree'],
            'geographic_distance': self._calculate_distance(
                source_info['geographic_location'],
                target_info['geographic_location']
            ),
            'policy_compatibility': self._check_policy_compat(
                source_info['peering_policy'],
                target_info['peering_policy']
            ),
            'common_neighbors': 0,
            'successful_peering': 0
        }])
        
        # Engineer features
        featured_df = self.feature_engineer.create_features(relationship, networks_df)
        X, feature_names = self.feature_engineer.select_features(featured_df)
        X_scaled = self.feature_engineer.scale_features(X, fit=False)
        
        # Get prediction
        confidence = self.model.predict_proba(X_scaled)[0, 1]
        
        # Get feature values
        feature_values = dict(zip(feature_names, X.iloc[0].values))
        
        explanation = {
            'source_as': source_as,
            'target_as': target_as,
            'confidence_score': float(confidence),
            'recommendation': 'Recommended' if confidence > 0.5 else 'Not Recommended',
            'source_network_type': source_info['network_type'],
            'target_network_type': target_info['network_type'],
            'geographic_proximity': 'Same region' if source_info['geographic_location'] == target_info['geographic_location'] else 'Different regions',
            'policy_compatibility': float(featured_df['policy_compatibility'].iloc[0]),
            'key_factors': self._get_key_factors(feature_values)
        }
        
        return explanation
    
    def _calculate_distance(self, loc1: str, loc2: str) -> float:
        """Calculate geographic distance (simplified)"""
        locations = ['US-East', 'US-West', 'EU', 'Asia', 'Other']
        distance_matrix = {
            ('US-East', 'US-East'): 0, ('US-East', 'US-West'): 50,
            ('US-East', 'EU'): 80, ('US-East', 'Asia'): 150,
            ('US-West', 'US-West'): 0, ('US-West', 'EU'): 120,
            ('US-West', 'Asia'): 100, ('EU', 'EU'): 0,
            ('EU', 'Asia'): 100, ('Asia', 'Asia'): 0,
        }
        key = tuple(sorted([loc1, loc2]))
        return distance_matrix.get(key, 100)
    
    def _check_policy_compat(self, policy1: str, policy2: str) -> float:
        """Check policy compatibility"""
        compatibility = {
            ('Open', 'Open'): 1.0, ('Open', 'Selective'): 0.8,
            ('Open', 'Restrictive'): 0.5, ('Selective', 'Selective'): 0.9,
            ('Selective', 'Restrictive'): 0.6, ('Restrictive', 'Restrictive'): 0.7,
        }
        key = tuple(sorted([policy1, policy2]))
        return compatibility.get(key, 0.5)
    
    def _get_key_factors(self, feature_values: Dict[str, float]) -> List[str]:
        """Identify key factors influencing the recommendation"""
        factors = []
        
        if feature_values.get('policy_compatibility', 0) > 0.8:
            factors.append("High policy compatibility")
        
        if feature_values.get('same_location', 0) == 1:
            factors.append("Same geographic location")
        
        if feature_values.get('network_quality_combined', 0) > 1000:
            factors.append("High combined network quality")
        
        if feature_values.get('traffic_balance', 0) < 100:
            factors.append("Balanced traffic volumes")
        
        if feature_values.get('common_neighbors', 0) > 20:
            factors.append("Many common peering partners")
        
        return factors if factors else ["Standard compatibility metrics"]


if __name__ == "__main__":
    print("=== Peering Partner Recommendation Engine ===\n")
    
    # Load data
    collector = DataCollector()
    networks_df, relationships_df = collector.collect_all_data()
    
    # Train a quick model (in practice, load pre-trained)
    from feature_engineering import FeatureEngineer
    from model_training import train_and_evaluate_pipeline
    
    engineer = FeatureEngineer()
    featured_df = engineer.create_features(relationships_df, networks_df)
    X, _ = engineer.select_features(featured_df)
    X_scaled = engineer.scale_features(X, fit=True)
    y = featured_df['successful_peering']
    
    model = train_and_evaluate_pipeline(X_scaled, y, model_type='xgboost')
    model.save_model("models/peering_recommendation_model.pkl")
    
    # Initialize recommendation engine
    engine = PeeringRecommendationEngine(
        "models/peering_recommendation_model.pkl",
        feature_engineer=engineer
    )
    
    # Example: Get recommendations for AS64512
    source_as = "AS64512"
    print(f"\n=== Top Peering Partner Recommendations for {source_as} ===\n")
    
    recommendations = engine.recommend_partners(
        source_as=source_as,
        candidate_networks=networks_df,
        networks_df=networks_df,
        top_k=5,
        min_confidence=0.5
    )
    
    print(recommendations[['target_as', 'confidence_score', 'network_type', 
                          'peering_policy', 'geographic_location']].to_string(index=False))
    
    # Explain a recommendation
    if not recommendations.empty:
        target_as = recommendations.iloc[0]['target_as']
        print(f"\n=== Explanation for {source_as} → {target_as} ===\n")
        explanation = engine.explain_recommendation(source_as, target_as, networks_df)
        
        for key, value in explanation.items():
            print(f"{key}: {value}")
