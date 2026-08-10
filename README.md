# Intelligent System for Underground Water Pipeline (WaterGuard)

WaterGuard is a Python backend pipeline for leak risk monitoring in underground water networks.
It simulates sensor data, trains machine learning models, scores pipe-level risk, and generates maps and alerts.
This repository is designed for practical backend execution and academic demonstration.

## Quick Links to Documentation

- **[Configuration Guide](docs/CONFIGURATION.md)** — Tune system parameters
- **[Logging Guide](docs/LOGGING.md)** — View and customize logs
- **[Database Setup](docs/DATABASE.md)** — PostgreSQL integration instructions

## Overview

This project detects leak risk in Chennai-like pipeline zones using a hybrid ML workflow:

- Isolation Forest for anomaly detection
- Random Forest for leak probability prediction
- Composite risk scoring for maintenance priority
- Folium-based interactive map output

## Key Features

- End-to-end pipeline: generate, preprocess, train, monitor
- Centralized settings in `config.py`
- Sensor validation before prediction
- Batch leak scoring for all pipes
- Console + file logging (`waterguard.log`)
- FastAPI-based REST endpoints
- PostgreSQL database integration (optional)

## Tech Stack

- Python 3.9+
- pandas, numpy
- scikit-learn, joblib
- matplotlib, seaborn, folium
- FastAPI, uvicorn
- SQLAlchemy, PostgreSQL

## Project Structure

```text
.
|-- main.py                      # Pipeline orchestrator
|-- config.py                    # Centralized settings
|-- api_server.py                # FastAPI REST endpoints
|-- db.py                        # Database connection layer
|-- models.py                    # SQLAlchemy ORM schemas
|-- logger_config.py             # Logging setup
|-- init_database.py             # Database initialization
|-- requirements.txt             # Python dependencies
|-- test_config.py               # Configuration validator
|-- src/
|   |-- data_generation.py       # Synthetic data simulation
|   |-- preprocessing.py         # Feature engineering
|   |-- train_model.py           # Model training + evaluation
|   |-- predict.py               # Prediction inference APIs
|   |-- visualize_map.py         # Risk map generation
|-- data/
|   |-- raw/                     # Raw generated data
|   |-- processed/               # Feature-enriched data
|   |-- locations/               # Pipe geolocation metadata
|-- models/                      # Serialized trained models (.pkl)
|-- outputs/
|   |-- maps/                    # HTML risk/network maps
|   |-- plots/                   # Confusion matrix & feature importance
|   |-- alerts.csv               # High-risk maintenance alerts
|-- docs/                        # Detailed documentation
|-- notebooks/                   # Exploration notebooks (optional)
```

## Installation & Setup

### 1. Clone and move into project

```bash
git clone <your-repo-url>
cd "Intelligent System for Underground Water Pipeline"
```

### 2. Create virtual environment

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify configuration (optional)

```bash
python test_config.py
```

## Usage

### Option 1: Run Original Pipeline

```bash
python main.py
```

Generates data → trains models → scores network risk → creates map & alerts.

### Option 2: Run API Server (FastAPI)

```bash
python api_server.py
```

Starts REST API at `http://localhost:8000`.

### Option 3: Run Individual Steps

```bash
python src/data_generation.py
python src/preprocessing.py
python src/train_model.py
```

## API Endpoints (FastAPI)

### Health Check
```bash
GET /
```

### Run Full Pipeline
```bash
POST /run-pipeline
```

### Single Prediction
```bash
POST /predict
```

Request body:
```json
{
  "Pressure": 52.3,
  "Flow": 18.2,
  "Demand": 13.0,
  "Pressure_Change": -1.8,
  "Flow_Change": 1.1,
  "Pressure_RollingMean": 55.0,
  "Pressure_RollingStd": 2.2,
  "Flow_RollingMean": 15.4,
  "Pressure_Demand_Ratio": 4.02,
  "Hour_of_Day": 19
}
```

Response:
```json
{
  "status": "Leak",
  "probability": 0.8125,
  "risk_level": "HIGH"
}
```

### Get Alerts
```bash
GET /alerts
```

## Pipeline Flow

`main.py` executes:

1. Generate synthetic sensor data
2. Preprocess and engineer features
3. Train Isolation Forest + Random Forest models
4. Validate recent readings per pipe
5. Score composite risk per zone
6. Generate maintenance alerts
7. Create interactive risk map

## Outputs

After running, expected artifacts:

- `data/raw/chennai_synthetic_data.csv`
- `data/processed/processed_data.csv`
- `models/isolation_forest.pkl`
- `models/random_forest.pkl`
- `outputs/plots/confusion_matrix.png`
- `outputs/plots/feature_importance.png`
- `outputs/maps/chennai_network_map.html`
- `outputs/alerts.csv`
- `waterguard.log`

## Database Integration (Optional)

To enable PostgreSQL:

```bash
# Create database
psql -U postgres -c "CREATE DATABASE waterguard;"

# Initialize tables
python init_database.py

# Start API (auto-initializes DB)
python api_server.py
```

See [Database Setup](docs/DATABASE.md) for detailed instructions.

## Configuration

All tunable parameters are in `config.py`:

- File paths and directory layout
- Simulation length and leak profile
- Feature set and model hyperparameters
- Monitoring window and risk thresholds
- Map visualization settings
- Database URL

See [Configuration Guide](docs/CONFIGURATION.md) for details.

## Logging

- Setup: `logger_config.py`
- Console logs: INFO level and above
- File logs: `waterguard.log` (all levels with timestamps)

See [Logging Guide](docs/LOGGING.md) for details.

## Troubleshooting

**Models not found:**
```bash
python main.py  # Train first
```

**Database connection error:**
- Verify PostgreSQL is running
- Check `DATABASE_URL` in `config.py`

**Missing dependencies:**
```bash
pip install -r requirements.txt
```

**Permission errors:**
- Verify write access to project root directory

## Quick Reference Commands

```bash
# Fresh setup
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# Run pipeline
python main.py

# Start API
python api_server.py

# Initialize database
python init_database.py

# Check configuration
python test_config.py
```

## License

Add your organization or project license here.

