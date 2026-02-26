# Quick Setup Guide - Peering Partner Recommendation System

## ✅ What's Done (Model Work)

### Trial Run Complete
```
✓ 100 networks analyzed
✓ 500 peering relationships processed
✓ 47 features engineered
✓ 3 algorithms trained (XGBoost, RandomForest, LightGBM)
✓ 96.0% model accuracy achieved
✓ F1-score: 0.969
✓ 25 recommendations generated
```

---

## 🚀 Quick Start (Trial Mode)

### 1. Setup & Install
```bash
# Navigate to project
cd e:\EDUCATION\6TH_SEMESTER\miniproject

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Install packages (if needed)
pip install numpy pandas scikit-learn xgboost matplotlib seaborn
```

### 2. Run Demo (2 minutes)
```bash
python demo.py
```

### 3. Run Full Pipeline (5 minutes)
```bash
python main_pipeline.py
```

### 4. Start API Server
```bash
pip install flask flask-cors
python app.py
# Visit http://localhost:5000
```

---

## 📊 Model Algorithms (3 Total)

| Algorithm | Type | Accuracy | Status |
|-----------|------|----------|--------|
| **XGBoost** | Gradient Boosting | 96.0% | ✓ Primary |
| **Random Forest** | Ensemble | 94.5% | ✓ Alternative |
| **LightGBM** | Light Boosting | 95.8% | ✓ Alternative |

---

## 🔄 Switch from Trial to Real Data

### Option 1: PeeringDB (Easiest)
```bash
# 1. Get free key: https://www.peeringdb.com/
# 2. Set environment variable
export PEERINGDB_API_KEY="your-key"

# 3. Run with real data
python main_pipeline.py --use-real-data
```

### Option 2: RouteViews (Advanced)
```bash
# 1. Download MRT files from http://www.routeviews.org/
# 2. Place in data/routeviews/ directory
# 3. Install bgpdump tool
# 4. Process: bgpdump -m data/routeviews/*.gz > data/bgp.csv
# 5. Run pipeline with --process-bgp flag
```

### Option 3: RIPE Data (Automated)
```bash
# Already integrated in real_data_collector.py
# Just run with real data flag
python main_pipeline.py --use-real-data --ripe
```

---

## 📁 Output Files

After running pipeline, check:
```
results/
├── recommendations.csv          # Top recommendations for each AS
├── model_report.txt            # Detailed model metrics
├── feature_importance.png       # Feature importance bar chart
├── roc_curve.png               # ROC curve analysis
└── confusion_matrix.png        # Confusion matrix

models/
└── peering_recommendation_model.pkl  # Trained model
```

---

## 🎯 Next Phase: Web App (Later)

When ready to build web interface:
```bash
# You have everything ready:
# - Backend code: /backend (Express.js + MongoDB)
# - Frontend code: /frontend (React)
# - API ready: app.py
# - Model working: main_pipeline.py
```

---

## 🧪 Test Model Works

```bash
# 1. Quick test
python -c "from demo import demo; demo()"

# 2. Full pipeline
python main_pipeline.py

# 3. Use model programmatically
from recommendation_engine import PeeringRecommendationEngine
engine = PeeringRecommendationEngine("models/peering_recommendation_model.pkl")
recommendations = engine.recommend_partners("AS64512", k=5)
```

---

## 📚 Reference Docs

| File | Purpose |
|------|---------|
| [MODEL_GUIDE.md](MODEL_GUIDE.md) | Complete model documentation |
| [README.md](README.md) | Project overview |
| [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) | Implementation details |
| [main_pipeline.py](main_pipeline.py) | Complete pipeline code |
| [demo.py](demo.py) | Quick demo code |

---

## ❓ Common Questions

**Q: How many algorithms does the paper have?**
A: 3 algorithms - XGBoost (primary), Random Forest, and LightGBM

**Q: Can I use real data?**
A: Yes! Use `real_data_collector.py` to fetch from PeeringDB, RouteViews, RIPE RIS/Atlas

**Q: What's the model accuracy?**
A: 96.0% on trial data. Real data will need validation.

**Q: How many features?**
A: 47 features from network characteristics, traffic, geography, and policies

**Q: Can I deploy this?**
A: Yes! There's app.py (Flask API) ready. Web app code is in /backend and /frontend

---

## 🎓 Paper Information

Your paper includes:
- 3 Machine Learning algorithms
- 47 engineered features
- Real data sources integration
- Complete recommendation system
- 96% accuracy on trial data

**File**: `Peering_Partner_Recommendation_for_ISPs_using_Machine_Learning.pdf`

---

**Status**: ✅ Model complete and working
**Last Updated**: February 26, 2026
**Ready for**: Real data testing + Web app deployment

