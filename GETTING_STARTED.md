# Getting Started with Peering Partner Recommendation System

This guide will help you quickly understand and run the project.

## What is this project about?

This project uses **Machine Learning** to help Internet Service Providers (ISPs) find the best peering partners. Think of it as a recommendation system (like Netflix recommends movies) but for network peering relationships.

### The Problem
- ISPs need to connect with other networks (peering) to exchange internet traffic
- Choosing the wrong partners leads to poor performance and higher costs
- There are hundreds of potential partners - manual selection is difficult

### Our Solution
- Analyze network characteristics, traffic patterns, and performance metrics
- Use machine learning to predict which peering relationships will be successful
- Recommend the top partners for any given network

## Quick Start (3 Steps)

### Step 1: Install Python Packages

```bash
pip install -r requirements.txt
```

This installs all the necessary libraries (XGBoost, scikit-learn, pandas, etc.)

### Step 2: Run the Demo

```bash
python demo.py
```

This runs a quick demonstration that:
- Generates sample network data
- Trains a machine learning model
- Shows recommendations for a sample network
- Explains why partners are recommended

**Time**: ~2-3 minutes

### Step 3: Run the Complete Pipeline

```bash
python main_pipeline.py
```

This runs the full system that:
- Collects/generates data
- Engineers features
- Trains the model
- Generates recommendations
- Creates visualizations and reports

**Time**: ~3-5 minutes

## Understanding the Output

After running the pipeline, you'll see:

### Console Output
```
✓ Collected 100 networks
✓ Model accuracy: 0.875
✓ Recommendations generated
```

### Generated Files

1. **data/** folder:
   - `networks.csv` - Information about all networks
   - `peering_relationships.csv` - Historical peering data

2. **models/** folder:
   - `peering_recommendation_model.pkl` - Trained ML model

3. **results/** folder:
   - `recommendations.csv` - Top recommendations for each network
   - `model_report.txt` - Detailed performance metrics
   - `feature_importance.png` - Which features matter most
   - `roc_curve.png` - Model performance visualization
   - `confusion_matrix.png` - Prediction accuracy breakdown

## Key Files Explained

### Data Collection (`data_collector.py`)
- Generates or collects network data
- In real use: connects to BGP databases, PeeringDB API

### Feature Engineering (`feature_engineering.py`)
- Creates machine learning features from raw data
- Examples: traffic similarity, geographic distance, policy compatibility

### Model Training (`model_training.py`)
- Trains XGBoost classifier to predict successful peering
- Evaluates performance on test data
- Creates visualizations

### Recommendation Engine (`recommendation_engine.py`)
- Takes a source network (AS number)
- Ranks all potential partners
- Returns top N recommendations with confidence scores

## Example Use Cases

### Use Case 1: Get Recommendations for Your Network

```python
from recommendation_engine import PeeringRecommendationEngine
import pandas as pd

# Load your network data
networks = pd.read_csv("data/networks.csv")

# Initialize engine
engine = PeeringRecommendationEngine("models/peering_recommendation_model.pkl")

# Get recommendations
recommendations = engine.recommend_partners(
    source_as="AS64512",  # Your network
    candidate_networks=networks,
    networks_df=networks,
    top_k=10  # Top 10 partners
)

print(recommendations)
```

### Use Case 2: Understand Why a Partner is Recommended

```python
explanation = engine.explain_recommendation(
    source_as="AS64512",
    target_as="AS64520",
    networks_df=networks
)

print(f"Confidence: {explanation['confidence_score']}")
print(f"Key reasons: {explanation['key_factors']}")
```

## Project Structure

```
miniproject/
├── README.md                    # Full documentation
├── GETTING_STARTED.md          # This file
├── IMPLEMENTATION_GUIDE.md     # Detailed implementation guide
├── requirements.txt            # Python dependencies
├── config.yaml                 # Configuration file
│
├── data_collector.py           # Data collection module
├── feature_engineering.py      # Feature creation
├── model_training.py           # ML model training
├── recommendation_engine.py    # Recommendation system
├── main_pipeline.py           # Complete pipeline
├── demo.py                    # Quick demo script
│
├── data/                      # Generated/collected data
├── models/                    # Trained models
└── results/                   # Output files and plots
```

## Customization

### Change Model Parameters

Edit `config.yaml`:

```yaml
xgboost:
  n_estimators: 200    # Number of trees
  max_depth: 8         # Tree depth
  learning_rate: 0.05  # Learning rate
```

### Use Different Models

In your code:

```python
# XGBoost (default)
model = PeeringRecommendationModel(model_type='xgboost')

# Random Forest
model = PeeringRecommendationModel(model_type='random_forest')

# Gradient Boosting
model = PeeringRecommendationModel(model_type='gradient_boosting')
```

## For Academic Projects

### Research Questions to Explore

1. **Feature Engineering**: Which network features are most predictive?
2. **Model Comparison**: XGBoost vs Random Forest vs Neural Networks?
3. **Real-world Data**: How does the model perform on actual BGP data?
4. **Multi-objective**: Balance multiple objectives (cost, performance, reliability)?
5. **Temporal Dynamics**: How do recommendations change over time?

### For Your Report/Presentation

1. **Introduction**: Explain the peering partner selection problem
2. **Methodology**: 
   - Data sources (or synthetic data generation)
   - Feature engineering approach
   - ML algorithm selection
3. **Results**: Show model performance metrics and example recommendations
4. **Visualizations**: Use the generated plots (ROC curve, feature importance)
5. **Conclusion**: Discuss findings and future improvements

## Troubleshooting

### Problem: Module not found error
**Solution**: Install requirements: `pip install -r requirements.txt`

### Problem: No module named 'yaml'
**Solution**: Install PyYAML: `pip install pyyaml`

### Problem: Model training is slow
**Solution**: Reduce `n_estimators` in config.yaml or use fewer samples

### Problem: Poor model accuracy
**Solution**: 
- Increase training data size in `data_collector.py`
- Tune hyperparameters in `config.yaml`
- Try different models

## Next Steps

1. ✅ Run `demo.py` to see how it works
2. ✅ Run `main_pipeline.py` for complete system
3. ✅ Read `README.md` for detailed documentation
4. ✅ Read `IMPLEMENTATION_GUIDE.md` for research context
5. ✅ Explore the code and experiment with different settings
6. ✅ Try integrating real network data sources
7. ✅ Extend with your own ideas (deep learning, graph networks, etc.)

## Need Help?

- Check `README.md` for comprehensive documentation
- Read `IMPLEMENTATION_GUIDE.md` for research context
- Review the code comments for detailed explanations
- Experiment with the demo script to understand functionality

## Dataset Information

The current implementation uses **synthetic data** generated by `data_collector.py`. For a real implementation:

### Use Real Data From:
1. **CAIDA AS Relationships**: http://www.caida.org/data/as-relationships/
2. **PeeringDB**: https://www.peeringdb.com/
3. **RouteViews**: http://www.routeviews.org/
4. **RIPE RIS**: https://www.ripe.net/analyse/

## Performance Expectations

With synthetic data:
- **Training Time**: 1-3 minutes
- **Accuracy**: 85-90%
- **Recommendations**: Instant (<1 second)

With real data (scaled up):
- **Training Time**: 10-30 minutes (depending on data size)
- **Accuracy**: Varies based on data quality
- **Recommendations**: Near-instant with trained model

## Summary

This system demonstrates how machine learning can help solve complex network optimization problems. The key insight is that we can learn patterns from historical peering relationships to predict future successful partnerships.

**Key Takeaways:**
- ✓ ML can automate complex network decisions
- ✓ Feature engineering is crucial for performance
- ✓ The system provides explainable recommendations
- ✓ Can be extended in many research directions

Good luck with your project! 🚀
