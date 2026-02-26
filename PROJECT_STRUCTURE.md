# Project Architecture and File Structure

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER INTERFACE                               │
│              (demo.py / main_pipeline.py)                        │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  RECOMMENDATION ENGINE                           │
│              (recommendation_engine.py)                          │
│  • Generate recommendations                                      │
│  • Diversity-aware selection                                     │
│  • Explain recommendations                                       │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  TRAINED ML MODEL                                │
│              (model_training.py)                                 │
│  • XGBoost Classifier                                           │
│  • Random Forest                                                │
│  • Gradient Boosting                                            │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FEATURE ENGINEERING                             │
│              (feature_engineering.py)                            │
│  • Create 40+ features                                          │
│  • Network similarity metrics                                    │
│  • Performance indicators                                        │
│  • Relationship features                                         │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  DATA COLLECTION                                 │
│              (data_collector.py)                                 │
│  • Network characteristics                                       │
│  • Peering relationships                                         │
│  • Performance metrics                                           │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
Raw Data → Feature Extraction → Model Training → Predictions → Recommendations
   ↓              ↓                    ↓              ↓              ↓
Networks    40+ Features         XGBoost      Probabilities    Top-K List
  +              +                   +              +              +
Relations   Normalized           Trained      Confidence      Explanations
```

## Directory Structure

```
miniproject/
│
├── 📄 README.md                     # Complete project documentation
├── 📄 GETTING_STARTED.md           # Quick start guide
├── 📄 IMPLEMENTATION_GUIDE.md      # Detailed implementation guide
├── 📄 FAQ.md                       # Frequently asked questions
├── 📄 PROJECT_STRUCTURE.md         # This file
├── 📄 plan.txt                     # Project plan and status
│
├── ⚙️ config.yaml                   # Configuration settings
├── 📦 requirements.txt             # Python dependencies
│
├── 🐍 data_collector.py            # Module 1: Data Collection
├── 🐍 feature_engineering.py       # Module 2: Feature Engineering
├── 🐍 model_training.py            # Module 3: Model Training
├── 🐍 recommendation_engine.py     # Module 4: Recommendation System
│
├── 🚀 main_pipeline.py             # Complete pipeline runner
├── 🎯 demo.py                      # Quick demonstration script
│
├── 📁 data/                        # Generated/collected data
│   ├── networks.csv                # Network information
│   └── peering_relationships.csv   # Historical peering data
│
├── 📁 models/                      # Trained models
│   └── peering_recommendation_model.pkl
│
└── 📁 results/                     # Output files
    ├── recommendations.csv         # Generated recommendations
    ├── model_report.txt           # Performance report
    ├── feature_importance.png     # Visualization
    ├── roc_curve.png             # Visualization
    └── confusion_matrix.png      # Visualization
```

## Module Details

### 1️⃣ data_collector.py (Lines: ~300)

**Purpose**: Collect and generate network data

**Key Classes**:
- `DataCollector`: Main data collection class

**Key Methods**:
- `generate_sample_data()`: Create synthetic network data
- `generate_peering_relationships()`: Create relationship data
- `collect_all_data()`: Orchestrate data collection
- `save_data()`: Persist data to files

**Inputs**: Configuration parameters
**Outputs**: networks_df, relationships_df

---

### 2️⃣ feature_engineering.py (Lines: ~350)

**Purpose**: Transform raw data into ML features

**Key Classes**:
- `FeatureEngineer`: Feature engineering pipeline

**Key Methods**:
- `create_features()`: Generate all features
- `_create_network_similarity_features()`: Network comparison metrics
- `_create_performance_features()`: Performance-based features
- `_create_interaction_features()`: Interaction terms
- `select_features()`: Select relevant features
- `scale_features()`: Normalize features

**Inputs**: networks_df, relationships_df
**Outputs**: Feature matrix X (40+ features)

**Feature Categories**:
```
Network Features (10+)
├── as_degree (source & target)
├── as_rank (source & target)
├── network_type (encoded)
├── peering_policy (encoded)
└── geographic_location (encoded)

Traffic Features (8+)
├── avg_traffic_volume
├── traffic_growth_rate
├── traffic_ratio
├── traffic_balance
├── traffic_asymmetry
└── peak_ratio

Performance Features (12+)
├── avg_latency
├── packet_loss_rate
├── jitter
├── bandwidth
├── network_quality_combined
└── (various combinations)

Relationship Features (10+)
├── geographic_distance
├── policy_compatibility
├── common_neighbors
├── degree_similarity
├── mutual_benefit_score
└── (various similarity metrics)
```

---

### 3️⃣ model_training.py (Lines: ~400)

**Purpose**: Train and evaluate ML models

**Key Classes**:
- `PeeringRecommendationModel`: ML model wrapper

**Key Methods**:
- `create_model()`: Initialize ML algorithm
- `train()`: Train the model
- `evaluate()`: Test performance
- `predict()`: Make predictions
- `predict_proba()`: Get confidence scores
- `plot_feature_importance()`: Visualize features
- `plot_roc_curve()`: ROC visualization
- `save_model()`: Persist model
- `load_model()`: Load model

**Supported Models**:
- XGBoost Classifier (default)
- Random Forest Classifier
- Gradient Boosting Classifier

**Evaluation Metrics**:
- Accuracy
- Precision
- Recall
- F1-Score
- ROC-AUC

**Inputs**: X (features), y (labels)
**Outputs**: Trained model, metrics, visualizations

---

### 4️⃣ recommendation_engine.py (Lines: ~350)

**Purpose**: Generate peering partner recommendations

**Key Classes**:
- `PeeringRecommendationEngine`: Recommendation system

**Key Methods**:
- `recommend_partners()`: Get top-K recommendations
- `recommend_with_diversity()`: Diversity-aware recommendations
- `explain_recommendation()`: Explain a specific recommendation

**Inputs**: source_as, candidate_networks, trained model
**Outputs**: Ranked recommendations with confidence scores

**Recommendation Features**:
```
Standard Recommendations
├── Ranked by confidence score
├── Filtered by minimum threshold
├── Top-K selection
└── Network information included

Diversity-Aware Recommendations
├── Balances confidence & diversity
├── Considers network type variety
├── Geographic distribution
└── Configurable diversity factor

Explainable Recommendations
├── Key factors identification
├── Policy compatibility analysis
├── Geographic proximity
└── Traffic balance assessment
```

---

### 5️⃣ main_pipeline.py (Lines: ~300)

**Purpose**: Orchestrate the complete system

**Pipeline Steps**:
1. Create directories
2. Collect data
3. Engineer features
4. Train model
5. Generate recommendations
6. Create visualizations
7. Generate report

**Inputs**: Configuration from config.yaml
**Outputs**: Complete system results

---

### 6️⃣ demo.py (Lines: ~250)

**Purpose**: Quick demonstration of system capabilities

**Demo Flow**:
1. Generate sample data
2. Show data statistics
3. Engineer features
4. Train model quickly
5. Generate recommendations
6. Explain top recommendation
7. Show diverse recommendations

**Best for**: First-time users, presentations, quick tests

---

## Data Models

### Network (AS) Model
```python
{
    'as_number': str,           # e.g., "AS64512"
    'network_type': str,        # Tier1, Tier2, ISP, Content, Enterprise
    'peering_policy': str,      # Open, Selective, Restrictive
    'as_degree': int,           # Number of connections
    'as_rank': int,             # Network rank (1-10000)
    'geographic_location': str, # US-East, US-West, EU, Asia, Other
    'avg_traffic_volume': float,# Average traffic in Gbps
    'traffic_growth_rate': float,# Growth rate (0.0-1.0)
    'peak_ratio': float,        # Peak to average ratio
    'traffic_asymmetry': float, # Upload/download ratio
    'avg_latency': float,       # Average latency in ms
    'packet_loss_rate': float,  # Packet loss rate (0.0-1.0)
    'jitter': float,            # Jitter in ms
    'bandwidth': int            # Bandwidth in Gbps
}
```

### Peering Relationship Model
```python
{
    'source_as': str,           # Source AS number
    'target_as': str,           # Target AS number
    'geographic_distance': float,# Distance metric
    'policy_compatibility': float,# Compatibility score (0-1)
    'common_neighbors': int,    # Number of common peers
    'successful_peering': int,  # Label: 0 or 1
    'peering_quality_score': float # Quality score (0-1)
}
```

### Recommendation Model
```python
{
    'target_as': str,           # Recommended partner
    'confidence_score': float,  # Confidence (0-1)
    'network_type': str,        # Partner network type
    'peering_policy': str,      # Partner policy
    'geographic_location': str, # Partner location
    'as_degree': int           # Partner connectivity
}
```

## Configuration (config.yaml)

```yaml
data_sources:
  # Data file locations

features:
  # Feature categories to include

model:
  type: xgboost
  test_size: 0.15
  validation_size: 0.15

xgboost:
  n_estimators: 200
  max_depth: 8
  learning_rate: 0.05
  # ... more parameters

recommendation:
  top_k: 10
  min_confidence: 0.7
  diversity_factor: 0.3

evaluation:
  metrics:
    - accuracy
    - precision
    - recall
    - f1_score
    - roc_auc
```

## Execution Flow

### Full Pipeline Execution

```
START
  │
  ├─► Create directories (data/, models/, results/)
  │
  ├─► DATA COLLECTION
  │   ├─► Generate/collect network data
  │   ├─► Generate peering relationships
  │   └─► Save to CSV files
  │
  ├─► FEATURE ENGINEERING
  │   ├─► Load data
  │   ├─► Create 40+ features
  │   ├─► Scale features
  │   └─► Prepare training data
  │
  ├─► MODEL TRAINING
  │   ├─► Split data (train/val/test)
  │   ├─► Train XGBoost model
  │   ├─► Evaluate performance
  │   └─► Save model
  │
  ├─► GENERATE RECOMMENDATIONS
  │   ├─► Load trained model
  │   ├─► For each network:
  │   │   ├─► Score all candidates
  │   │   ├─► Rank by confidence
  │   │   └─► Return top-K
  │   └─► Save recommendations
  │
  ├─► CREATE VISUALIZATIONS
  │   ├─► Feature importance plot
  │   ├─► ROC curve
  │   └─► Confusion matrix
  │
  ├─► GENERATE REPORT
  │   └─► Save model_report.txt
  │
END
```

## Performance Characteristics

### Time Complexity

| Operation | Synthetic Data | Large Scale | Complexity |
|-----------|---------------|-------------|------------|
| Data Collection | ~1 sec | ~1 min | O(n) |
| Feature Engineering | ~2 sec | ~2 min | O(n²) |
| Model Training | ~30 sec | ~10 min | O(n log n) |
| Prediction | <1 sec | <5 sec | O(n) |
| Recommendation | <1 sec | <2 sec | O(n log k) |

### Space Complexity

| Component | Memory | Disk |
|-----------|--------|------|
| Network Data | ~10 MB | ~1 MB |
| Features | ~50 MB | ~5 MB |
| Trained Model | ~20 MB | ~10 MB |
| Total | ~80 MB | ~16 MB |

## Dependencies

### Core Dependencies
- **Python**: 3.8+
- **NumPy**: Numerical computing
- **Pandas**: Data manipulation
- **scikit-learn**: ML algorithms and preprocessing

### ML Libraries
- **XGBoost**: Gradient boosting
- **LightGBM**: Fast gradient boosting (optional)
- **CatBoost**: Categorical boosting (optional)

### Visualization
- **Matplotlib**: Basic plotting
- **Seaborn**: Statistical visualization
- **Plotly**: Interactive plots (optional)

### Other
- **NetworkX**: Graph analysis (optional)
- **PyYAML**: Configuration files
- **Joblib**: Model persistence

## Extension Points

### Adding New Features
1. Edit `feature_engineering.py`
2. Add feature creation in `_create_*_features()` methods
3. Add to `select_features()` list

### Adding New Models
1. Edit `model_training.py`
2. Add case in `create_model()` method
3. Import model class
4. Configure parameters

### Adding New Data Sources
1. Edit `data_collector.py`
2. Add new collection method
3. Parse data to standard format
4. Integrate in `collect_all_data()`

### Creating API
1. Install Flask/FastAPI
2. Create API endpoints
3. Load model at startup
4. Handle requests
5. Return JSON responses

## Best Practices

1. **Data Quality**: Always validate input data
2. **Feature Scaling**: Use StandardScaler for features
3. **Model Validation**: Use cross-validation
4. **Hyperparameter Tuning**: Use GridSearch or RandomSearch
5. **Model Persistence**: Save models with joblib
6. **Documentation**: Keep code comments updated
7. **Testing**: Test each module independently
8. **Monitoring**: Track model performance over time

## Troubleshooting Guide

| Issue | Solution |
|-------|----------|
| Import errors | `pip install -r requirements.txt` |
| Slow training | Reduce n_estimators or data size |
| Poor accuracy | More data, better features, tune hyperparameters |
| Memory error | Process data in batches |
| Model not loading | Check file path and permissions |

---

**Last Updated**: February 26, 2026
**Version**: 1.0
**Status**: Production Ready for Academic Use
