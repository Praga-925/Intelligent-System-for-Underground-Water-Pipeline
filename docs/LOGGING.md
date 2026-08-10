# Logging System - Quick Reference

## What Changed

### ✅ New File: `logger_config.py`
Professional logging setup with:
- **File logging**: All messages saved to `waterguard.log`
- **Console logging**: INFO and above displayed to screen
- **Formatted output**: Timestamps, log levels, module names

### ✅ Updated Files

#### `main.py`
- Replaced all `print()` statements with logging
- Logging levels used:
  - `logger.info()` - Normal pipeline steps
  - `logger.warning()` - High risk pipes detected
  - `logger.error()` - File not found, data errors
  - `logger.critical()` - Fatal errors
  - `logger.debug()` - Detailed diagnostic info

#### `src/train_model.py`
- Replaced all `print()` statements with logging
- Added detailed logging for:
  - Data loading
  - Model training progress
  - Evaluation metrics
  - Feature importance
  - Model saving

## Benefits

✅ **Professional output** with timestamps and severity levels  
✅ **Persistent logs** saved to `waterguard.log` file  
✅ **Better debugging** with detailed trace information  
✅ **Production-ready** logging infrastructure  
✅ **No functionality lost** - all original features work  

## Usage

### Run the pipeline normally:
```bash
python main.py
```

### View the log file:
```bash
# View entire log
cat waterguard.log

# View last 50 lines
tail -n 50 waterguard.log

# View only errors
grep ERROR waterguard.log
```

### Log File Location:
- `waterguard.log` (in project root directory)

## Log Format

### Console Output:
```
INFO - [1/4] Generating synthetic sensor data...
INFO - Data generation completed successfully
WARNING - Pipe_C → Max Risk: 0.85 (HIGH)
ERROR - Required file not found: data/raw/file.csv
```

### Log File Output:
```
2026-02-27 14:30:15 - __main__ - INFO - [1/4] Generating synthetic sensor data...
2026-02-27 14:30:18 - __main__ - INFO - Data generation completed successfully
2026-02-27 14:30:45 - __main__ - WARNING - Pipe_C → Max Risk: 0.85 (HIGH)
2026-02-27 14:30:50 - __main__ - ERROR - Required file not found: data/raw/file.csv
```

## Log Levels

| Level | When to Use | Example |
|-------|-------------|---------|
| **DEBUG** | Detailed diagnostic info | "Loaded 10,800 records from processed data" |
| **INFO** | Normal operations | "Model training completed successfully" |
| **WARNING** | Important notices | "Pipe_C → Max Risk: 0.85 (HIGH)" |
| **ERROR** | Recoverable errors | "Required file not found" |
| **CRITICAL** | Fatal errors | "Pipeline execution failed completely" |

## Customization

### Change log file location:
```python
# In main.py
logger = setup_logging(log_file="logs/waterguard.log")
```

### Change log level:
```python
# In main.py
logger = setup_logging(level=logging.DEBUG)  # Show DEBUG messages
```

### Disable console output (file only):
Edit `logger_config.py`:
```python
# Comment out or remove console_handler
# console_handler = logging.StreamHandler(sys.stdout)
# logger.addHandler(console_handler)
```

### Add logging to other modules:

```python
# At the top of any module
import logging

# Get logger for this module
logger = logging.getLogger(__name__)

# Use in code
logger.info("Processing started")
logger.error("Something went wrong")
```

## Examples

### Success Run:
```
INFO - ============================================================
INFO - WaterGuard Chennai Pipeline - Starting
INFO - ============================================================
INFO - [1/4] Generating synthetic sensor data...
INFO - Data generation completed successfully
INFO - [2/4] Preprocessing data...
INFO - Data preprocessing completed successfully
INFO - [3/4] Training models (Isolation Forest + Random Forest)...
INFO - Model training completed successfully
INFO - [4/4] Running network-wide leak monitoring (Last 24 Hours)...
INFO - Analyzing 5 pipeline zones
INFO - ------------------------------------------------------------
INFO - Network Risk Status (Last 24 Hours)
INFO - ------------------------------------------------------------
INFO - Pipe_A → Max Risk: 0.23 (LOW)
INFO - Pipe_B → Max Risk: 0.45 (MEDIUM)
WARNING - Pipe_C → Max Risk: 0.82 (HIGH)
INFO - Pipe_D → Max Risk: 0.38 (LOW)
INFO - Pipe_E → Max Risk: 0.51 (MEDIUM)
INFO - Network map saved at: outputs/maps/chennai_network_map.html
INFO - Found 3 pipe(s) with elevated risk
INFO - ============================================================
INFO - Pipeline Completed Successfully
INFO - ============================================================
```

### Error Run:
```
INFO - ============================================================
INFO - WaterGuard Chennai Pipeline - Starting
INFO - ============================================================
INFO - [1/4] Generating synthetic sensor data...
INFO - Data generation completed successfully
INFO - [2/4] Preprocessing data...
ERROR - Required file not found: data/raw/chennai_synthetic_data.csv
ERROR - Please ensure all data files are in place and previous steps completed successfully
WARNING - Pipeline completed with errors
```

## Troubleshooting

### Log file not created
- Check write permissions in project directory
- Verify `logger_config.py` exists

### No console output
- Check that console_handler is added in `logger_config.py`
- Verify logging level is not set too high

### Too much output
- Increase log level from INFO to WARNING:
  ```python
  logger = setup_logging(level=logging.WARNING)
  ```

## Best Practices

✅ Use **INFO** for progress updates  
✅ Use **WARNING** for important alerts  
✅ Use **ERROR** for failures that don't stop execution  
✅ Use **CRITICAL** for fatal errors  
✅ Include context in log messages  
✅ Use `exc_info=True` for exceptions to include stack trace  

## Migration to Other Modules

To add logging to other modules (data_generation.py, preprocessing.py, etc.):

1. Add import at top:
```python
import logging
logger = logging.getLogger(__name__)
```

2. Replace print statements:
```python
# Before
print("Processing data...")
print(f"ERROR: {error}")

# After
logger.info("Processing data...")
logger.error(f"ERROR: {error}")
```

3. No changes needed to main.py - logging is already configured!

## Summary

✅ **Professional logging** implemented  
✅ **File logging** to waterguard.log  
✅ **Console output** for real-time monitoring  
✅ **main.py** fully updated  
✅ **train_model.py** fully updated  
✅ **All functionality preserved**  
✅ **Ready for production use**  
