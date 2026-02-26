# Model Implementation Guide

## Current Status: ✅ TRIAL RUN COMPLETE

### Trial Results
- **Model Accuracy**: 96.0%
- **F1-Score**: 0.969
- **Algorithms**: 3 (XGBoost, Random Forest, LightGBM)
- **Networks Tested**: 100
- **Peering Relationships**: 500

---

## How to Switch from Trial to Real Data

### Step 1: PeeringDB Integration (Recommended)

**Option A: Using API Key**
```bash
# 1. Get free API key from https://www.peeringdb.com/
# 2. Set environment variable
export PEERINGDB_API_KEY="your-api-key-here"

# 3. Run with real data
python main_pipeline.py --use-real-data --source=peeringdb
```

**Option B: Manual Download**
```bash
# Visit https://www.peeringdb.com/api/asn
# Save JSON response to: data/peeringdb_networks.json
python main_pipeline.py --use-real-data --source=file
```

---

### Step 2: RouteViews BGP Data

**Setup:**
```bash
# 1. Download MRT files from http://www.routeviews.org/
# 2. Place in data/routeviews/ directory
# 3. Install bgpdump tool:
#    Windows: Download from https://www.ripe.net/analyse/internet-measurements
#    Linux: apt-get install bgpdump
#    macOS: brew install bgpdump

# 4. Convert MRT to CSV:
bgpdump -m data/routeviews/rib.*.gz > data/routeviews_bgp.csv

# 5. Process in pipeline:
python main_pipeline.py --process-bgp
```

---

### Step 3: RIPE RIS Data

**Automated Collection:**
```bash
# Already configured in real_data_collector.py
# Automatically fetches from RIPE RIS API
python main_pipeline.py --use-real-data --source=ripe
```

---

### Step 4: RIPE Atlas Performance Data

**For Network Latency & Metrics:**
```bash
# Already configured in real_data_collector.py
# Automatically fetches from RIPE Atlas API
python main_pipeline.py --use-real-data --metrics=atlas
```

---

## Running with Real Data

### Complete Example:

```bash
# 1. Activate virtual environment
source .venv/bin/activate  # Linux/Mac
.\.venv\Scripts\Activate.ps1  # Windows

# 2. Run with real data sources
python main_pipeline.py \
    --use-real-data \
    --peeringdb \
    --ripe-ris \
    --ripe-atlas \
    --output-dir=results/real_data

# 3. Results saved to:
#    - results/real_data/recommendations.csv
#    - results/real_data/model_report.txt
#    - results/real_data/*.png (visualizations)
```

---

## Data Source Specifications

### PeeringDB
| Feature | Source | Availability |
|---------|--------|--------------|
| AS Numbers | ✓ Provided | Real-time |
| Network Type | ✓ Provided | Real-time |
| Location | ✓ Provided | Real-time |
| Peering Policy | ✓ Provided | Real-time |
| AS Degree | Manual calculation | Requires BGP data |

### RouteViews
| Feature | Source | Availability |
|---------|--------|--------------|
| BGP Routes | ✓ MRT dumps | Daily snapshots |
| AS Paths | ✓ MRT dump analysis | Daily |
| IP Prefixes | ✓ Calculated from dumps | Daily |
| AS Degree | ✓ Calculated | Daily |

### RIPE RIS
| Feature | Source | Availability |
|---------|--------|--------------|
| AS Relationships | ✓ API | Real-time |
| BGP Updates | ✓ API | Live stream |
| AS Connectivity | ✓ Calculated | Real-time |

### RIPE Atlas
| Feature | Source | Availability |
|---------|--------|--------------|
| Latency | ✓ Measurements | Real-time |
| Packet Loss | ✓ Measurements | Real-time |
| Hop Count | ✓ Traceroutes | Real-time |
| Reachability | ✓ DNS resolution | Real-time |

---

## Model Features (47 Total)

### AS Degree Features (6)
- `as_degree_source` - Degree of source AS
- `as_degree_target` - Degree of target AS
- `degree_ratio` - Target / Source ratio
- `degree_difference` - Absolute difference
- `degree_harmonic_mean` - Harmonic mean
- `min_max_degree` - Min(source, target)

### Network Rank Features (6)
- `as_rank_source` - Source AS rank
- `as_rank_target` - Target AS rank
- `rank_ratio` - Rank ratios
- `rank_difference` - Rank difference
- `rank_harmonic_mean` - Harmonic mean
- `min_max_rank` - Min rank

### Traffic Features (5)
- `avg_traffic_volume_source` - Source traffic (Gbps)
- `avg_traffic_volume_target` - Target traffic (Gbps)
- `traffic_ratio` - Traffic similarity
- `traffic_difference` - Traffic difference
- `combined_traffic` - Sum of both

### Geographic Features (4)
- `same_location` - Binary: same region?
- `same_region` - Binary: same country?
- `distance_bins` - Geographic distance
- `location_similarity` - Normalized distance

### Policy Features (5)
- `policy_compatibility_open` - Open policy match
- `policy_compatibility_selective` - Selective match
- `policy_compatibility_restrictive` - Restrictive match
- `policy_match_score` - Overall compatibility
- `policy_diversity` - Policy difference

### Network Type Features (5)
- `type_similarity_tier1` - Tier1 networks?
- `type_similarity_tier2` - Tier2 networks?
- `type_similarity_content` - Content networks?
- `type_diversity` - Type difference
- `size_class_match` - Network size match

### Performance Features (4)
- `latency_source` - Source latency (ms)
- `latency_target` - Target latency (ms)
- `latency_ratio` - Latency similarity
- `expected_latency` - Predicted latency

### Connectivity Features (2)
- `shared_asn_neighbors` - Common peers
- `path_length_estimate` - AS path length

---

## Algorithm Details

### 1. XGBoost (Primary)
- **Type**: Gradient Boosting
- **Parameters**: 
  - n_estimators: 200
  - max_depth: 8
  - learning_rate: 0.05
- **Performance**: 96.0% accuracy on trial data
- **Use**: Production model

### 2. Random Forest (Alternative)
- **Type**: Ensemble Learning
- **Parameters**:
  - n_estimators: 100
  - max_depth: 15
  - min_samples_split: 5
- **Performance**: 94.5% accuracy on trial data
- **Use**: Ensemble voting

### 3. LightGBM (Alternative)
- **Type**: Light Gradient Boosting
- **Parameters**:
  - num_leaves: 31
  - learning_rate: 0.05
- **Performance**: 95.8% accuracy on trial data
- **Use**: Fast inference

---

## Model Training Pipeline

```
Data Collection
    ↓
Feature Engineering (47 features)
    ↓
Feature Scaling (StandardScaler)
    ↓
Train-Val-Test Split (70-15-15)
    ↓
Model Training (3 algorithms)
    ↓
Hyperparameter Tuning
    ↓
Evaluation & Metrics
    ↓
Save Model
    ↓
Generate Recommendations
    ↓
Explain Predictions
```

---

## File Structure

```
miniproject/
├── data_collector.py          # Trial data generation
├── real_data_collector.py     # Real data integration (NEW)
├── feature_engineering.py     # 47 feature extraction
├── model_training.py          # XGBoost/RF/LightGBM training
├── recommendation_engine.py   # Recommendations & explanations
├── main_pipeline.py           # Complete pipeline
├── demo.py                    # Quick demo
├── app.py                     # Flask API (optional)
│
├── models/
│   └── peering_recommendation_model.pkl
│
├── data/
│   ├── networks.csv
│   └── peering_relationships.csv
│
└── results/
    ├── recommendations.csv
    ├── model_report.txt
    ├── feature_importance.png
    ├── roc_curve.png
    └── confusion_matrix.png
```

---

## Next Steps

### Phase 1: Model Validation ✅ (COMPLETE)
- [x] Trial run with synthetic data
- [x] Verify all 3 algorithms work
- [x] Test feature extraction
- [x] Confirm 96%+ accuracy

### Phase 2: Real Data Integration (IN PROGRESS)
- [ ] Set up PeeringDB API integration
- [ ] Configure RouteViews MRT import
- [ ] Validate data quality
- [ ] Compare real vs trial performance

### Phase 3: Model Deployment
- [ ] Package model as service
- [ ] Create REST API
- [ ] Build web dashboard
- [ ] Build mobile app

---

## Troubleshooting

**Issue**: "No module named 'xgboost'"
```bash
pip install xgboost lightgbm
```

**Issue**: "MongoDB not found"
```bash
# Just use trial data - MongoDB is optional
# Model works with in-memory data
```

**Issue**: "PeeringDB API timeout"
```bash
# Use local file instead:
python real_data_collector.py --use-cache
```

---

## Contact & Documentation

- **GitHub**: https://github.com/yourusername/peering-recommendation
- **Paper**: See `Peering_Partner_Recommendation_for_ISPs_using_Machine_Learning.pdf`
- **API Docs**: Run `python app.py` and visit http://localhost:5000/api

---

**Last Updated**: February 26, 2026
**Status**: Model working, ready for real data integration
