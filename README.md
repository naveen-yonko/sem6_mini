# Peering Partner Recommendation System

> Machine Learning-based system for recommending optimal peering partners to Internet Service Providers (ISPs)

## 📋 Overview

This project implements a machine learning system that helps ISPs identify and select optimal peering partners. The system analyzes network characteristics, traffic patterns, performance metrics, and AS relationships to predict successful peering outcomes.

## 🎯 Key Features

- **Automated Data Collection**: Collects network data from multiple sources
- **Advanced Feature Engineering**: Creates 40+ features from raw network data
- **Multiple ML Models**: Supports XGBoost, Random Forest, and Gradient Boosting
- **Intelligent Recommendations**: Provides ranked list of potential peering partners
- **Explainable AI**: Explains why specific partners are recommended
- **Diversity-Aware**: Balances recommendation quality with portfolio diversity
- **Comprehensive Evaluation**: Multiple metrics and visualizations

## 📊 What Problem Does This Solve?

ISPs face challenges in selecting peering partners:
- **Manual Selection is Complex**: Hundreds of potential partners, multiple criteria
- **Performance Impact**: Wrong choices affect network performance and costs
- **Dynamic Environment**: Network conditions change constantly
- **Limited Resources**: Cannot peer with everyone

**Our Solution**: ML-powered recommendation system that:
- Predicts successful peering relationships
- Recommends top partners based on multiple factors
- Considers traffic balance, latency, policy compatibility, and more
- Continuously learns from new data

## 🏗️ System Architecture

```
┌─────────────────┐
│ Data Collection │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    Feature      │
│  Engineering    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  ML Model       │
│  Training       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Recommendation  │
│    Engine       │
└─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Clone or navigate to the project directory**

```bash
cd "e:\EDUCATION\6TH_SEMESTER\miniproject"
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

### Running the Complete Pipeline

Run the entire pipeline with one command:

```bash
python main_pipeline.py
```

This will:
1. Generate sample network data
2. Engineer features
3. Train the ML model
4. Generate recommendations
5. Create visualizations and reports

### Output Files

After running, you'll find:

```
data/
├── networks.csv                    # Network characteristics
└── peering_relationships.csv       # Historical peering data

models/
└── peering_recommendation_model.pkl # Trained model

results/
├── recommendations.csv             # Generated recommendations
├── model_report.txt               # Performance report
├── feature_importance.png         # Feature importance plot
├── roc_curve.png                  # ROC curve
└── confusion_matrix.png           # Confusion matrix
```

## 📖 Usage Examples

### Example 1: Get Recommendations for a Specific AS

```python
from recommendation_engine import PeeringRecommendationEngine
from feature_engineering import FeatureEngineer
import pandas as pd

# Load data
networks_df = pd.read_csv("data/networks.csv")

# Initialize engine
engineer = FeatureEngineer()
engine = PeeringRecommendationEngine(
    "models/peering_recommendation_model.pkl",
    feature_engineer=engineer
)

# Get recommendations
recommendations = engine.recommend_partners(
    source_as="AS64512",
    candidate_networks=networks_df,
    networks_df=networks_df,
    top_k=10,
    min_confidence=0.7
)

print(recommendations)
```

### Example 2: Explain a Recommendation

```python
explanation = engine.explain_recommendation(
    source_as="AS64512",
    target_as="AS64520",
    networks_df=networks_df
)

print(f"Confidence: {explanation['confidence_score']:.3f}")
print(f"Recommendation: {explanation['recommendation']}")
print(f"Key Factors: {explanation['key_factors']}")
```

### Example 3: Train Custom Model

```python
from model_training import PeeringRecommendationModel
from feature_engineering import FeatureEngineer
import pandas as pd

# Load and prepare data
relationships_df = pd.read_csv("data/peering_relationships.csv")
networks_df = pd.read_csv("data/networks.csv")

engineer = FeatureEngineer()
featured_df = engineer.create_features(relationships_df, networks_df)
X, _ = engineer.select_features(featured_df)
X_scaled = engineer.scale_features(X, fit=True)
y = featured_df['successful_peering']

# Train model
model = PeeringRecommendationModel(model_type='xgboost')
model.train(X_scaled, y)
model.save_model("models/my_custom_model.pkl")
```

## 🔬 Model Features

The system uses 40+ engineered features across multiple categories:

### Network-Level Features
- AS degree (number of connections)
- AS rank (based on customer cone size)
- Network type (Tier 1/2, ISP, Content Provider)
- Peering policy (Open, Selective, Restrictive)

### Traffic-Based Features
- Average traffic volume
- Traffic growth rate
- Peak-to-average ratio
- Traffic asymmetry

### Performance Features
- Average latency
- Packet loss rate
- Jitter
- Bandwidth availability

### Relationship Features
- Common neighbors
- Geographic distance
- Policy compatibility
- Network similarity metrics

## 📈 Model Performance

Typical performance on synthetic data:

- **Accuracy**: 85-90%
- **Precision**: 82-88%
- **Recall**: 80-85%
- **F1-Score**: 81-86%
- **ROC-AUC**: 0.90-0.95

## 🛠️ Module Descriptions

### `data_collector.py`
Handles data collection and generation. In production, connect to:
- BGP routing databases (RouteViews, RIPE RIS)
- PeeringDB API
- Network performance monitoring systems

### `feature_engineering.py`
Creates machine learning features from raw network data:
- Network similarity metrics
- Performance indicators
- Relationship features
- Interaction terms

### `model_training.py`
Trains and evaluates ML models:
- Supports multiple algorithms (XGBoost, Random Forest, etc.)
- Cross-validation
- Hyperparameter tuning
- Performance visualization

### `recommendation_engine.py`
Generates recommendations:
- Ranks potential partners
- Diversity-aware selection
- Explainable recommendations
- Confidence scoring

### `main_pipeline.py`
End-to-end pipeline orchestration

## 🔄 Workflow

### For Research/Academic Projects

1. **Data Collection**: Use the provided synthetic data generator or collect real BGP data
2. **Experimentation**: Try different feature combinations and models
3. **Evaluation**: Compare models using multiple metrics
4. **Visualization**: Generate plots for your paper/presentation
5. **Documentation**: Use the generated reports

### For Production Deployment

1. **Replace Synthetic Data**: Connect to real data sources (PeeringDB, RIPE, etc.)
2. **Feature Validation**: Validate features with domain experts
3. **Model Retraining**: Set up periodic retraining pipeline
4. **API Integration**: Deploy recommendation engine as REST API
5. **Monitoring**: Track recommendation quality and user feedback

## 📊 Data Sources (For Real Implementation)

### Public Datasets
- **CAIDA AS Relationships**: http://www.caida.org/data/as-relationships/
- **RouteViews**: http://www.routeviews.org/
- **RIPE RIS**: https://www.ripe.net/analyse/internet-measurements/routing-information-service-ris
- **PeeringDB**: https://www.peeringdb.com/

### Performance Data
- **RIPE Atlas**: https://atlas.ripe.net/
- **Measurement Lab**: https://www.measurementlab.net/

## 🎓 Research Context

This implementation is based on concepts from:
- Network optimization
- Collaborative filtering
- Learning to rank
- Graph neural networks
- Internet topology analysis

## 📝 Configuration

Edit `config.yaml` to customize:
- Data sources
- Feature selection
- Model parameters
- Recommendation settings

## 🧪 Testing

Run individual modules:

```bash
# Test data collection
python data_collector.py

# Test feature engineering
python feature_engineering.py

# Test model training
python model_training.py

# Test recommendations
python recommendation_engine.py
```

## 🔍 Troubleshooting

### Issue: ImportError for packages
**Solution**: Install all requirements: `pip install -r requirements.txt`

### Issue: Memory error with large datasets
**Solution**: Reduce `n_networks` in data_collector.py or process data in batches

### Issue: Poor model performance
**Solution**: 
- Increase training data
- Tune hyperparameters in config.yaml
- Try different model types

## 📚 Further Improvements

- [ ] Real-time data integration from BGP feeds
- [ ] Deep learning models (Neural Collaborative Filtering)
- [ ] Multi-objective optimization (cost + performance + reliability)
- [ ] Online learning for dynamic updates
- [ ] Graph neural networks for topology-aware recommendations
- [ ] Reinforcement learning for sequential peering decisions
- [ ] REST API for production deployment
- [ ] Web dashboard for visualization

## 🤝 Contributing

For academic projects:
1. Experiment with different feature engineering approaches
2. Try advanced ML models (deep learning, graph networks)
3. Add real-world data sources
4. Improve evaluation metrics

## 📄 License

This project is for educational and research purposes.

## 📧 Contact

For questions about implementation or research collaboration, refer to the project documentation or course materials.

## 🙏 Acknowledgments

- CAIDA for AS relationship data
- RIPE NCC for routing data
- PeeringDB community
- Open source ML libraries (scikit-learn, XGBoost)

---

**Note**: This implementation uses synthetic data for demonstration. For production use, integrate with real network data sources and validate with domain experts.
