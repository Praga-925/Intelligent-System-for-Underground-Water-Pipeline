# Configuration System - User Guide

## Overview

WaterGuard now uses a centralized configuration system. All hardcoded values have been moved to **`config.py`**, making the system easy to customize and maintain.

## What Changed

### ✅ Centralized in `config.py`:
- File paths for data, models, and outputs
- Model hyperparameters (Random Forest, Isolation Forest)
- Risk thresholds (HIGH, MEDIUM, LOW)
- Monitoring window (24 hours)
- Data generation settings (90 days, pipe zones)
- Visualization settings (colors, map coordinates)

### ✅ All modules now import config:
```python
import config
```

## How to Use Config

### 1. Basic Usage - No Changes Needed

Run the system normally:
```bash
python main.py
```

Everything works with default settings from `config.py`.

### 2. Customizing Settings

Edit **`config.py`** to change system behavior:

#### Change Monitoring Window (24 hours → 48 hours)
```python
# In config.py, line ~100
MONITORING_WINDOW_HOURS = 48  # Changed from 24
```

#### Adjust Risk Thresholds
```python
# In config.py, line ~103-104
RISK_THRESHOLD_HIGH = 0.8     # Changed from 0.7 (more conservative)
RISK_THRESHOLD_MEDIUM = 0.5   # Changed from 0.4
```

#### Increase Simulation Period (90 days → 180 days)
```python
# In config.py, line ~44
N_SIMULATION_DAYS = 180  # 6 months of data
```

#### Tune Model Parameters
```python
# In config.py, line ~88-93
RF_N_ESTIMATORS = 300     # More trees (better accuracy, slower)
RF_MAX_DEPTH = 15         # Deeper trees
```

#### Add New Pipeline Zone
```python
# In config.py, line ~47
PIPE_IDS = ['Pipe_A', 'Pipe_B', 'Pipe_C', 'Pipe_D', 'Pipe_E', 'Pipe_F']

# In config.py, line ~50-56
PIPE_LEAK_RISK = {
    'Pipe_A': 0.10,
    'Pipe_B': 0.15,
    'Pipe_C': 0.25,
    'Pipe_D': 0.12,
    'Pipe_E': 0.08,
    'Pipe_F': 0.18  # New zone
}
```

Then add coordinates to `data/locations/chennai_pipes.csv`:
```csv
Pipe_F,13.0500,80.2500
```

## Configuration Categories

### 📁 File Paths
```python
config.RAW_DATA_FILE
config.PROCESSED_DATA_FILE
config.ISOLATION_FOREST_MODEL
config.RANDOM_FOREST_MODEL
config.NETWORK_MAP_FILE
# ... and more
```

### 📊 Data Generation
```python
config.N_SIMULATION_DAYS          # 90
config.PIPE_IDS                   # ['Pipe_A', ...]
config.PIPE_LEAK_RISK            # {Pipe_A: 0.10, ...}
config.BASE_PRESSURE             # 60
config.LEAK_DURATION_MIN         # 6 hours
config.LEAK_DURATION_MAX         # 13 hours
```

### 🤖 Model Parameters
```python
config.RANDOM_STATE              # 42
config.ISO_FOREST_CONTAMINATION  # 0.15
config.RF_N_ESTIMATORS           # 200
config.RF_MAX_DEPTH              # 10
config.TEST_SIZE                 # 0.2
config.FEATURE_COLUMNS           # ['Pressure', 'Flow', ...]
```

### 📈 Monitoring & Risk
```python
config.MONITORING_WINDOW_HOURS   # 24
config.RISK_THRESHOLD_HIGH       # 0.7
config.RISK_THRESHOLD_MEDIUM     # 0.4
config.MAP_RISK_THRESHOLD        # 0.5
```

### 🗺️ Visualization
```python
config.MAP_CENTER_LAT            # 13.0827 (Chennai)
config.MAP_CENTER_LON            # 80.2707
config.MAP_ZOOM_START            # 11
config.MAP_COLOR_HIGH_RISK       # "red"
config.MAP_COLOR_MEDIUM_RISK     # "orange"
```

## Helper Functions

### Get Risk Level
```python
import config

risk = 0.75
level = config.get_risk_level(risk)  # Returns "HIGH"
```

### Get Map Color
```python
import config

risk = 0.6
color = config.get_map_color(risk)  # Returns "orange"
```

### Create Directories
```python
import config

config.ensure_directories()  # Creates all required folders
```

## Example Use Cases

### Scenario 1: Increase Sensitivity

Want to catch more potential leaks (more false alarms)?

```python
# In config.py
RISK_THRESHOLD_HIGH = 0.6      # Lower threshold
RISK_THRESHOLD_MEDIUM = 0.3
MAP_RISK_THRESHOLD = 0.4       # Show more pipes on map
```

### Scenario 2: Production Environment

Want more stable, conservative predictions?

```python
# In config.py
RISK_THRESHOLD_HIGH = 0.8      # Higher threshold
RISK_THRESHOLD_MEDIUM = 0.5
RF_N_ESTIMATORS = 300          # More trees for stability
N_SIMULATION_DAYS = 180        # More training data
```

### Scenario 3: Real-time Monitoring

Want shorter monitoring windows?

```python
# In config.py
MONITORING_WINDOW_HOURS = 6    # Last 6 hours only
```

### Scenario 4: Different City

Want to adapt for another city?

```python
# In config.py
MAP_CENTER_LAT = 28.7041       # Delhi coordinates
MAP_CENTER_LON = 77.1025
MAP_ZOOM_START = 10

# Update data/locations/chennai_pipes.csv with new coordinates
```

## Testing Configuration

Before running the main pipeline, test your configuration:

```bash
python test_config.py
```

This will verify:
- All settings are valid
- Paths are correct
- Helper functions work
- Directories can be created

## Backward Compatibility

✅ **All existing code works without changes**

The configuration system is fully backward compatible. If you have custom scripts using the old hardcoded values, they will still work. Just import config and update gradually.

## Benefits

### ✅ Easy Customization
Change one file instead of hunting through multiple modules

### ✅ No Code Duplication
All values defined once in config.py

### ✅ Type Safety
Use Path objects instead of strings

### ✅ Documentation
All settings documented in one place

### ✅ Easy Experimentation
Try different parameters without modifying core logic

## Troubleshooting

### Config not found
```
ModuleNotFoundError: No module named 'config'
```
**Solution**: Make sure `config.py` is in the project root directory.

### Path not found
```
FileNotFoundError: [Errno 2] No such file or directory
```
**Solution**: Run `config.ensure_directories()` or let the pipeline create them automatically.

### Invalid threshold values
```
Risk thresholds must satisfy: 0 <= MEDIUM < HIGH <= 1
```
**Solution**: Adjust thresholds in config.py to maintain proper ordering.

## Summary

**Before (Hardcoded):**
```python
# In main.py
if risk > 0.7:
    return "HIGH"

# In data_generation.py
start_time = pd.Timestamp.now() - pd.Timedelta(days=90)
```

**After (Centralized):**
```python
# In main.py
if risk > config.RISK_THRESHOLD_HIGH:
    return "HIGH"

# In data_generation.py
start_time = pd.Timestamp.now() - pd.Timedelta(days=config.N_SIMULATION_DAYS)
```

**One place to change everything: `config.py`** 🎯
