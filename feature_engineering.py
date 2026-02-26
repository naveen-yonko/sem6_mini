"""
Feature Engineering Module for Peering Partner Recommendation System

This module creates features from raw network data for machine learning models.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from typing import Tuple, List
import warnings
warnings.filterwarnings('ignore')


class FeatureEngineer:
    """Handles feature engineering for the recommendation system"""
    
    def __init__(self):
        """Initialize feature engineer with scalers and encoders"""
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = []
        
    def create_features(self, relationships_df: pd.DataFrame, 
                       networks_df: pd.DataFrame) -> pd.DataFrame:
        """
        Create comprehensive features from relationship and network data
        
        Args:
            relationships_df: DataFrame with peering relationships
            networks_df: DataFrame with network characteristics
            
        Returns:
            DataFrame with engineered features
        """
        df = relationships_df.copy()
        
        # Merge network characteristics for source and target
        df = self._merge_network_features(df, networks_df)
        
        # Create derived features
        df = self._create_network_similarity_features(df)
        df = self._create_performance_features(df)
        df = self._create_interaction_features(df)
        
        # Encode categorical variables
        df = self._encode_categorical_features(df)
        
        return df
    
    def _merge_network_features(self, relationships_df: pd.DataFrame,
                                networks_df: pd.DataFrame) -> pd.DataFrame:
        """Merge network features for source and target ASes"""
        df = relationships_df.copy()
        
        # Merge for source AS
        source_features = networks_df.add_suffix('_source')
        source_features = source_features.rename(
            columns={'as_number_source': 'source_as'}
        )
        df = df.merge(source_features, on='source_as', how='left')
        
        # Merge for target AS
        target_features = networks_df.add_suffix('_target')
        target_features = target_features.rename(
            columns={'as_number_target': 'target_as'}
        )
        df = df.merge(target_features, on='target_as', how='left')
        
        return df
    
    def _create_network_similarity_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create features measuring network similarity"""
        # Degree similarity
        df['degree_ratio'] = df['as_degree_source'] / (df['as_degree_target'] + 1)
        df['degree_difference'] = abs(df['as_degree_source'] - df['as_degree_target'])
        df['degree_harmonic_mean'] = 2 / (1/(df['as_degree_source']+1) + 1/(df['as_degree_target']+1))
        
        # Rank similarity
        df['rank_ratio'] = df['as_rank_source'] / (df['as_rank_target'] + 1)
        df['rank_difference'] = abs(df['as_rank_source'] - df['as_rank_target'])
        
        # Traffic similarity
        df['traffic_ratio'] = df['avg_traffic_volume_source'] / (df['avg_traffic_volume_target'] + 1)
        df['traffic_balance'] = abs(df['avg_traffic_volume_source'] - df['avg_traffic_volume_target'])
        df['traffic_total'] = df['avg_traffic_volume_source'] + df['avg_traffic_volume_target']
        
        # Growth alignment
        df['growth_alignment'] = abs(df['traffic_growth_rate_source'] - df['traffic_growth_rate_target'])
        
        return df
    
    def _create_performance_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create performance-related features"""
        # Combined latency
        df['latency_combined'] = (df['avg_latency_source'] + df['avg_latency_target']) / 2
        df['latency_max'] = df[['avg_latency_source', 'avg_latency_target']].max(axis=1)
        
        # Combined packet loss
        df['packet_loss_combined'] = (df['packet_loss_rate_source'] + df['packet_loss_rate_target']) / 2
        
        # Combined jitter
        df['jitter_combined'] = (df['jitter_source'] + df['jitter_target']) / 2
        
        # Bandwidth compatibility
        df['bandwidth_min'] = df[['bandwidth_source', 'bandwidth_target']].min(axis=1)
        df['bandwidth_max'] = df[['bandwidth_source', 'bandwidth_target']].max(axis=1)
        df['bandwidth_ratio'] = df['bandwidth_min'] / (df['bandwidth_max'] + 1)
        
        # Quality score
        df['network_quality_source'] = (
            1 / (1 + df['avg_latency_source']) * 
            (1 - df['packet_loss_rate_source']) *
            df['bandwidth_source']
        )
        df['network_quality_target'] = (
            1 / (1 + df['avg_latency_target']) * 
            (1 - df['packet_loss_rate_target']) *
            df['bandwidth_target']
        )
        df['network_quality_combined'] = (
            df['network_quality_source'] + df['network_quality_target']
        ) / 2
        
        return df
    
    def _create_interaction_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create interaction features"""
        # Network type matching
        df['same_network_type'] = (
            df['network_type_source'] == df['network_type_target']
        ).astype(int)
        
        # Geographic proximity
        df['same_location'] = (
            df['geographic_location_source'] == df['geographic_location_target']
        ).astype(int)
        
        # Policy compatibility score (already exists from data collection)
        # But let's ensure it's there
        if 'policy_compatibility' not in df.columns:
            df['policy_compatibility'] = 0.5  # default
        
        # Mutual benefit score
        df['mutual_benefit_score'] = (
            df['degree_harmonic_mean'] *
            df['policy_compatibility'] *
            (1 / (1 + df['geographic_distance'])) *
            df['network_quality_combined']
        )
        
        return df
    
    def _encode_categorical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical features"""
        categorical_cols = [
            'network_type_source', 'network_type_target',
            'peering_policy_source', 'peering_policy_target',
            'geographic_location_source', 'geographic_location_target'
        ]
        
        for col in categorical_cols:
            if col in df.columns:
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    df[f'{col}_encoded'] = self.label_encoders[col].fit_transform(
                        df[col].astype(str)
                    )
                else:
                    df[f'{col}_encoded'] = self.label_encoders[col].transform(
                        df[col].astype(str)
                    )
        
        return df
    
    def select_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Select relevant features for model training
        
        Args:
            df: DataFrame with all features
            
        Returns:
            Tuple of (feature_df, feature_names)
        """
        # Numeric features to use
        numeric_features = [
            'as_degree_source', 'as_degree_target',
            'degree_ratio', 'degree_difference', 'degree_harmonic_mean',
            'as_rank_source', 'as_rank_target',
            'rank_ratio', 'rank_difference',
            'avg_traffic_volume_source', 'avg_traffic_volume_target',
            'traffic_ratio', 'traffic_balance', 'traffic_total',
            'traffic_growth_rate_source', 'traffic_growth_rate_target',
            'growth_alignment',
            'avg_latency_source', 'avg_latency_target',
            'latency_combined', 'latency_max',
            'packet_loss_rate_source', 'packet_loss_rate_target',
            'packet_loss_combined',
            'jitter_source', 'jitter_target', 'jitter_combined',
            'bandwidth_source', 'bandwidth_target',
            'bandwidth_min', 'bandwidth_max', 'bandwidth_ratio',
            'network_quality_source', 'network_quality_target',
            'network_quality_combined',
            'geographic_distance',
            'policy_compatibility',
            'common_neighbors',
            'same_network_type',
            'same_location',
            'mutual_benefit_score'
        ]
        
        # Encoded categorical features
        encoded_features = [col for col in df.columns if col.endswith('_encoded')]
        
        # Combine all features
        feature_cols = []
        for col in numeric_features + encoded_features:
            if col in df.columns:
                feature_cols.append(col)
        
        self.feature_names = feature_cols
        
        return df[feature_cols], feature_cols
    
    def scale_features(self, X: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """
        Scale features using StandardScaler
        
        Args:
            X: Feature DataFrame
            fit: Whether to fit the scaler (True for training, False for inference)
            
        Returns:
            Scaled feature DataFrame
        """
        if fit:
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X)
        
        return pd.DataFrame(X_scaled, columns=X.columns, index=X.index)
    
    def get_feature_importance_names(self) -> List[str]:
        """Get list of feature names for importance analysis"""
        return self.feature_names


if __name__ == "__main__":
    # Example usage
    from data_collector import DataCollector
    
    # Load data
    collector = DataCollector()
    networks_df, relationships_df = collector.collect_all_data()
    
    # Engineer features
    engineer = FeatureEngineer()
    featured_df = engineer.create_features(relationships_df, networks_df)
    
    print("=== Feature Engineering Complete ===")
    print(f"Total columns: {len(featured_df.columns)}")
    print(f"\nFeature columns sample:")
    print(featured_df.columns.tolist()[:20])
    
    # Select features
    X, feature_names = engineer.select_features(featured_df)
    print(f"\n=== Selected {len(feature_names)} features ===")
    print(feature_names)
    
    # Scale features
    X_scaled = engineer.scale_features(X, fit=True)
    print(f"\n=== Scaled Features ===")
    print(X_scaled.head())
    
    print(f"\nFeature matrix shape: {X_scaled.shape}")
