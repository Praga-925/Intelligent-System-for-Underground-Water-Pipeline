"""
WaterGuard Configuration File
Centralized configuration for all system parameters and paths.
"""

import os
from pathlib import Path

# ====================================
# PROJECT PATHS
# ====================================

# Base directory (project root)
BASE_DIR = Path(__file__).parent

# Data directories
DATA_DIR = BASE_DIR / "data"
DATA_RAW = DATA_DIR / "raw"
DATA_PROCESSED = DATA_DIR / "processed"
DATA_LOCATIONS = DATA_DIR / "locations"

# Model directory
MODELS_DIR = BASE_DIR / "models"

# Output directories
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_PLOTS = OUTPUTS_DIR / "plots"
OUTPUTS_MAPS = OUTPUTS_DIR / "maps"

# Specific file paths
RAW_DATA_FILE = DATA_RAW / "chennai_synthetic_data.csv"
PROCESSED_DATA_FILE = DATA_PROCESSED / "processed_data.csv"
LOCATIONS_FILE = DATA_LOCATIONS / "chennai_pipes.csv"

ISOLATION_FOREST_MODEL = MODELS_DIR / "isolation_forest.pkl"
RANDOM_FOREST_MODEL = MODELS_DIR / "random_forest.pkl"

CONFUSION_MATRIX_PLOT = OUTPUTS_PLOTS / "confusion_matrix.png"
FEATURE_IMPORTANCE_PLOT = OUTPUTS_PLOTS / "feature_importance.png"
NETWORK_MAP_FILE = OUTPUTS_MAPS / "chennai_network_map.html"
ALERTS_FILE = OUTPUTS_DIR / "alerts.csv"

# ====================================
# DATA GENERATION SETTINGS
# ====================================

# Number of days to simulate
N_SIMULATION_DAYS = 90

# Pipeline zones
PIPE_IDS = ['Pipe_A', 'Pipe_B', 'Pipe_C', 'Pipe_D', 'Pipe_E']

# Pipe-specific leak risk probabilities (daily)
PIPE_LEAK_RISK = {
    'Pipe_A': 0.20,
    'Pipe_B': 0.30,
    'Pipe_C': 0.40,  # High-risk old zone
    'Pipe_D': 0.25,
    'Pipe_E': 0.18
}

# Leak duration range (hours)
LEAK_DURATION_MIN = 6
LEAK_DURATION_MAX = 13  # Exclusive (6-12 hours)

# Sensor baseline values
BASE_PRESSURE = 60
PRESSURE_SENSOR_NOISE = 1.5
FLOW_SENSOR_NOISE = 1.5

# Leak impact ranges
LEAK_PRESSURE_DROP_MIN = 5
LEAK_PRESSURE_DROP_MAX = 15
LEAK_FLOW_INCREASE_MIN = 2
LEAK_FLOW_INCREASE_MAX = 6

# ====================================
# FEATURE ENGINEERING
# ====================================

# Features used for model training and prediction
# Original features + temporal features for improved anomaly detection
FEATURE_COLUMNS = [
    'Pressure', 'Flow', 'Demand',           # Base sensor readings
    'Pressure_Change', 'Flow_Change',       # First-order changes
    'Pressure_RollingMean',                 # 6-hour rolling mean of Pressure
    'Pressure_RollingStd',                  # 6-hour rolling std of Pressure
    'Flow_RollingMean',                     # 6-hour rolling mean of Flow
    'Pressure_Demand_Ratio',                # Pressure/Demand ratio
    'Hour_of_Day'                           # Temporal pattern (0-23)
]

# Target variable
TARGET_COLUMN = 'Leak_Status'

# ====================================
# MODEL PARAMETERS
# ====================================

# Random seed for reproducibility
RANDOM_STATE = 42

# Train-test split
TEST_SIZE = 0.2

# Isolation Forest parameters
ISO_FOREST_CONTAMINATION = 0.15  # Expected proportion of anomalies

# Random Forest parameters
RF_N_ESTIMATORS = 200
RF_MAX_DEPTH = 10

# Prediction probability cap
MAX_PREDICTION_PROBABILITY = 0.95

# ====================================
# MONITORING SETTINGS
# ====================================

# Time window for network monitoring (hours)
MONITORING_WINDOW_HOURS = 24

# Risk threshold classification
RISK_THRESHOLD_HIGH = 0.5
RISK_THRESHOLD_MEDIUM = 0.3

# Map display threshold (only show pipes above this risk)
MAP_RISK_THRESHOLD = 0.5

# ====================================
# SENSOR VALIDATION SETTINGS
# ====================================

# Valid sensor ranges (loose validation to allow abnormal but realistic behavior)
PRESSURE_MIN = 5.0     # bar (minimum operational pressure)
PRESSURE_MAX = 100.0   # bar (maximum safe pressure)
FLOW_MIN = 1.0         # m³/h (minimum flow)
FLOW_MAX = 60.0        # m³/h (maximum expected flow)
DEMAND_MIN = 0.0       # m³/h (zero demand at night)
DEMAND_MAX = 40.0      # m³/h (maximum peak demand)

# Flow-Demand consistency threshold
# Flow can exceed demand during leaks (absolute difference, not ratio)
FLOW_DEMAND_DIFF_MAX = 25.0  # m³/h - allows leak conditions

# ====================================
# VISUALIZATION SETTINGS
# ====================================

# Map center (Chennai coordinates)
MAP_CENTER_LAT = 13.0827
MAP_CENTER_LON = 80.2707
MAP_ZOOM_START = 11

# Risk color coding for map markers
MAP_COLOR_HIGH_RISK = "red"      # Risk > 0.8
MAP_COLOR_MEDIUM_RISK = "orange" # Risk > 0.5
MAP_COLOR_LOW_RISK = "green"     # Risk <= 0.5

MAP_HIGH_RISK_THRESHOLD = 0.8
MAP_MEDIUM_RISK_THRESHOLD = 0.5

# Plot settings
PLOT_FIGSIZE_SMALL = (6, 4)
PLOT_COLORMAP = 'Blues'

# ====================================
# DATABASE SETTINGS
# ====================================

# PostgreSQL connection URL
# Format: postgresql://username:password@host:port/database
# Default: local PostgreSQL instance
DATABASE_URL = os.getenv("DATABASE_URL") or "postgresql://postgres:Praga%4029@localhost:5432/waterguard"

# ====================================
# HELPER FUNCTIONS
# ====================================

def ensure_directories():
    """Create all necessary directories if they don't exist."""
    directories = [
        DATA_RAW,
        DATA_PROCESSED,
        DATA_LOCATIONS,
        MODELS_DIR,
        OUTPUTS_PLOTS,
        OUTPUTS_MAPS
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


def get_risk_level(risk_probability):
    """
    Convert risk probability to risk category.
    
    Args:
        risk_probability (float): Leak probability (0.0 to 1.0)
    
    Returns:
        str: "HIGH", "MEDIUM", or "LOW"
    """
    if risk_probability > RISK_THRESHOLD_HIGH:
        return "HIGH"
    elif risk_probability > RISK_THRESHOLD_MEDIUM:
        return "MEDIUM"
    else:
        return "LOW"


def get_map_color(risk_probability):
    """
    Get marker color based on risk probability.
    
    Args:
        risk_probability (float): Leak probability (0.0 to 1.0)
    
    Returns:
        str: Color name for map marker
    """
    if risk_probability > MAP_HIGH_RISK_THRESHOLD:
        return MAP_COLOR_HIGH_RISK
    elif risk_probability > MAP_MEDIUM_RISK_THRESHOLD:
        return MAP_COLOR_MEDIUM_RISK
    else:
        return MAP_COLOR_LOW_RISK
