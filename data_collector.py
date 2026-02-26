"""
Data Collection Module for Peering Partner Recommendation System

This module handles data collection from various sources:
- BGP routing data
- AS relationship data
- Network performance metrics
- PeeringDB information
"""

import pandas as pd
import numpy as np
import requests
from typing import Dict, List, Tuple
import json
import time
from datetime import datetime


class DataCollector:
    """Handles collection of network data from various sources"""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the data collector with configuration"""
        self.config = self._load_config(config_path)
        
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            import yaml
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except:
            return {}
    
    def generate_sample_data(self, n_networks: int = 100) -> pd.DataFrame:
        """
        Generate synthetic sample data for testing
        In production, replace this with actual data collection
        
        Args:
            n_networks: Number of networks to generate
            
        Returns:
            DataFrame with network features
        """
        np.random.seed(42)
        
        # Generate AS numbers
        as_numbers = [f"AS{64512 + i}" for i in range(n_networks)]
        
        # Network types
        network_types = np.random.choice(
            ['Tier1', 'Tier2', 'ISP', 'Content', 'Enterprise'],
            size=n_networks,
            p=[0.05, 0.15, 0.3, 0.3, 0.2]
        )
        
        # Peering policies
        peering_policies = np.random.choice(
            ['Open', 'Selective', 'Restrictive'],
            size=n_networks,
            p=[0.3, 0.5, 0.2]
        )
        
        # Generate features
        data = {
            'as_number': as_numbers,
            'network_type': network_types,
            'peering_policy': peering_policies,
            'as_degree': np.random.randint(5, 200, n_networks),
            'as_rank': np.random.randint(1, 10000, n_networks),
            'geographic_location': np.random.choice(
                ['US-East', 'US-West', 'EU', 'Asia', 'Other'],
                n_networks
            ),
            'avg_traffic_volume': np.random.exponential(500, n_networks),  # Gbps
            'traffic_growth_rate': np.random.normal(0.05, 0.02, n_networks),
            'peak_ratio': np.random.uniform(1.5, 3.0, n_networks),
            'traffic_asymmetry': np.random.uniform(0.5, 2.0, n_networks),
            'avg_latency': np.random.exponential(50, n_networks),  # ms
            'packet_loss_rate': np.random.exponential(0.01, n_networks),
            'jitter': np.random.exponential(5, n_networks),  # ms
            'bandwidth': np.random.choice([10, 40, 100, 400], n_networks),  # Gbps
            'timestamp': datetime.now()
        }
        
        return pd.DataFrame(data)
    
    def generate_peering_relationships(self, networks_df: pd.DataFrame, 
                                      n_relationships: int = 500) -> pd.DataFrame:
        """
        Generate sample peering relationships
        
        Args:
            networks_df: DataFrame with network information
            n_relationships: Number of peering relationships to generate
            
        Returns:
            DataFrame with peering relationships and outcomes
        """
        np.random.seed(42)
        
        as_numbers = networks_df['as_number'].tolist()
        
        relationships = []
        for _ in range(n_relationships):
            # Select two random networks
            as1, as2 = np.random.choice(as_numbers, size=2, replace=False)
            
            # Get network info
            net1 = networks_df[networks_df['as_number'] == as1].iloc[0]
            net2 = networks_df[networks_df['as_number'] == as2].iloc[0]
            
            # Calculate features for this relationship
            relationship = {
                'source_as': as1,
                'target_as': as2,
                'source_type': net1['network_type'],
                'target_type': net2['network_type'],
                'source_degree': net1['as_degree'],
                'target_degree': net2['as_degree'],
                'geographic_distance': self._calculate_geo_distance(
                    net1['geographic_location'], 
                    net2['geographic_location']
                ),
                'policy_compatibility': self._check_policy_compatibility(
                    net1['peering_policy'],
                    net2['peering_policy']
                ),
                'traffic_balance': abs(net1['avg_traffic_volume'] - net2['avg_traffic_volume']),
                'latency_combined': (net1['avg_latency'] + net2['avg_latency']) / 2,
                'common_neighbors': np.random.randint(0, 50),
            }
            
            # Determine if this would be a successful peering (label)
            # Based on various factors (simplified model)
            success_score = (
                (relationship['policy_compatibility'] * 0.3) +
                (1 / (1 + relationship['geographic_distance'] / 100) * 0.2) +
                (min(relationship['source_degree'], relationship['target_degree']) / 200 * 0.3) +
                (relationship['common_neighbors'] / 50 * 0.2)
            )
            
            relationship['successful_peering'] = 1 if success_score > 0.5 else 0
            relationship['peering_quality_score'] = success_score
            
            relationships.append(relationship)
        
        return pd.DataFrame(relationships)
    
    def _calculate_geo_distance(self, loc1: str, loc2: str) -> float:
        """Calculate simplified geographic distance"""
        # Simplified distance matrix
        locations = ['US-East', 'US-West', 'EU', 'Asia', 'Other']
        distance_matrix = {
            ('US-East', 'US-East'): 0,
            ('US-East', 'US-West'): 50,
            ('US-East', 'EU'): 80,
            ('US-East', 'Asia'): 150,
            ('US-East', 'Other'): 100,
            ('US-West', 'US-West'): 0,
            ('US-West', 'EU'): 120,
            ('US-West', 'Asia'): 100,
            ('US-West', 'Other'): 100,
            ('EU', 'EU'): 0,
            ('EU', 'Asia'): 100,
            ('EU', 'Other'): 100,
            ('Asia', 'Asia'): 0,
            ('Asia', 'Other'): 100,
            ('Other', 'Other'): 0,
        }
        
        key = tuple(sorted([loc1, loc2]))
        return distance_matrix.get(key, 100)
    
    def _check_policy_compatibility(self, policy1: str, policy2: str) -> float:
        """Check compatibility of peering policies"""
        compatibility = {
            ('Open', 'Open'): 1.0,
            ('Open', 'Selective'): 0.8,
            ('Open', 'Restrictive'): 0.5,
            ('Selective', 'Selective'): 0.9,
            ('Selective', 'Restrictive'): 0.6,
            ('Restrictive', 'Restrictive'): 0.7,
        }
        
        key = tuple(sorted([policy1, policy2]))
        return compatibility.get(key, 0.5)
    
    def collect_all_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Collect all required data
        
        Returns:
            Tuple of (networks_df, relationships_df)
        """
        print("Collecting network data...")
        networks_df = self.generate_sample_data(n_networks=100)
        
        print("Collecting peering relationship data...")
        relationships_df = self.generate_peering_relationships(
            networks_df, 
            n_relationships=500
        )
        
        return networks_df, relationships_df
    
    def save_data(self, networks_df: pd.DataFrame, 
                  relationships_df: pd.DataFrame,
                  output_dir: str = "data"):
        """Save collected data to files"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        networks_df.to_csv(f"{output_dir}/networks.csv", index=False)
        relationships_df.to_csv(f"{output_dir}/peering_relationships.csv", index=False)
        
        print(f"Data saved to {output_dir}/")


if __name__ == "__main__":
    # Example usage
    collector = DataCollector()
    networks_df, relationships_df = collector.collect_all_data()
    
    print(f"\nCollected {len(networks_df)} networks")
    print(f"Collected {len(relationships_df)} peering relationships")
    print(f"Successful peerings: {relationships_df['successful_peering'].sum()}")
    
    collector.save_data(networks_df, relationships_df)
    
    print("\n=== Sample Network Data ===")
    print(networks_df.head())
    
    print("\n=== Sample Relationship Data ===")
    print(relationships_df.head())
