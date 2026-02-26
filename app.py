"""
Flask Web API for Peering Partner Recommendation System
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import joblib
import os
from data_collector import DataCollector
from feature_engineering import FeatureEngineer
from recommendation_engine import PeeringRecommendationEngine

app = Flask(__name__)
CORS(app)

# Global variables
model_path = "models/peering_recommendation_model.pkl"
feature_engineer = FeatureEngineer()
engine = None

@app.before_request
def load_engine():
    """Load engine on first request"""
    global engine
    if engine is None and os.path.exists(model_path):
        engine = PeeringRecommendationEngine(model_path, feature_engineer)

@app.route('/')
def home():
    """API Home"""
    return jsonify({
        "status": "success",
        "message": "Peering Partner Recommendation API v1.0",
        "endpoints": {
            "GET /api/health": "Check API health",
            "GET /api/algorithms": "List algorithms used",
            "POST /api/recommend": "Get recommendations",
            "POST /api/explain": "Explain a recommendation",
            "GET /api/networks": "Get available networks"
        }
    })

@app.route('/api/health')
def health():
    """Health check"""
    return jsonify({
        "status": "healthy",
        "model_loaded": engine is not None,
        "timestamp": pd.Timestamp.now().isoformat()
    })

@app.route('/api/algorithms')
def algorithms():
    """List algorithms"""
    return jsonify({
        "total_algorithms": 3,
        "algorithms": [
            {
                "name": "XGBoost",
                "type": "Gradient Boosting",
                "status": "Primary Model"
            },
            {
                "name": "Random Forest",
                "type": "Ensemble Learning",
                "status": "Alternative Model"
            },
            {
                "name": "LightGBM",
                "type": "Light Gradient Boosting",
                "status": "Alternative Model"
            }
        ],
        "description": "Multi-algorithm ensemble for optimal peering partner recommendations"
    })

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """Generate recommendations for a source AS"""
    global engine
    
    if engine is None:
        return jsonify({"error": "Model not loaded"}), 400
    
    try:
        data = request.json
        source_as = data.get('source_as')
        top_k = data.get('top_k', 5)
        
        if not source_as:
            return jsonify({"error": "source_as required"}), 400
        
        # Get recommendations
        recommendations = engine.recommend_partners(source_as, k=top_k)
        
        return jsonify({
            "status": "success",
            "source_as": source_as,
            "total_recommendations": len(recommendations),
            "recommendations": recommendations
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/explain', methods=['POST'])
def explain():
    """Explain why a recommendation was made"""
    global engine
    
    if engine is None:
        return jsonify({"error": "Model not loaded"}), 400
    
    try:
        data = request.json
        source_as = data.get('source_as')
        target_as = data.get('target_as')
        
        if not source_as or not target_as:
            return jsonify({"error": "source_as and target_as required"}), 400
        
        explanation = engine.explain_recommendation(source_as, target_as)
        
        return jsonify({
            "status": "success",
            "source_as": source_as,
            "target_as": target_as,
            "explanation": explanation
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/api/networks')
def networks():
    """Get list of available networks"""
    try:
        # Load sample networks
        collector = DataCollector()
        networks_df, _ = collector.collect_all_data()
        
        networks_list = networks_df[['as_number', 'network_type', 'geographic_location']].head(20).to_dict('records')
        
        return jsonify({
            "status": "success",
            "total_networks": len(networks_df),
            "sample_networks": networks_list
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
