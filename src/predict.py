import joblib
import pandas as pd
import config

# DB imports
from db import SessionLocal
from models import SensorData, Predictions, Alerts

# Cache for loaded models
_models_cache = {}


def _load_models():
    if 'iso' not in _models_cache:
        try:
            _models_cache['iso'] = joblib.load(str(config.ISOLATION_FOREST_MODEL))
            _models_cache['rf'] = joblib.load(str(config.RANDOM_FOREST_MODEL))
        except Exception as e:
            print(f"ERROR loading models: {e}")
            raise

    return _models_cache['iso'], _models_cache['rf']


def validate_sensor_data(data_df):
    """
    Validate sensor readings for range and consistency checks.

    Returns:
        tuple: (valid_mask, issues)
    """
    issues = {
        'pressure_out_of_range': 0,
        'flow_out_of_range': 0,
        'demand_out_of_range': 0,
        'flow_demand_inconsistent': 0,
    }

    valid_mask = pd.Series([True] * len(data_df), index=data_df.index)

    pressure_invalid = (data_df['Pressure'] < config.PRESSURE_MIN) | (data_df['Pressure'] > config.PRESSURE_MAX)
    issues['pressure_out_of_range'] = int(pressure_invalid.sum())
    valid_mask &= ~pressure_invalid

    flow_invalid = (data_df['Flow'] < config.FLOW_MIN) | (data_df['Flow'] > config.FLOW_MAX)
    issues['flow_out_of_range'] = int(flow_invalid.sum())
    valid_mask &= ~flow_invalid

    demand_invalid = (data_df['Demand'] < config.DEMAND_MIN) | (data_df['Demand'] > config.DEMAND_MAX)
    issues['demand_out_of_range'] = int(demand_invalid.sum())
    valid_mask &= ~demand_invalid

    flow_demand_diff = (data_df['Flow'] - data_df['Demand']).abs()
    consistency_invalid = flow_demand_diff > config.FLOW_DEMAND_DIFF_MAX
    issues['flow_demand_inconsistent'] = int(consistency_invalid.sum())
    valid_mask &= ~consistency_invalid

    return valid_mask, issues


# 🔥 ENHANCED: Save complete prediction record to DB
def save_to_db(sample_data, risk_level, probability, pipe_id=None, location=None):
    """
    Store complete monitoring record: sensor data + prediction + context.
    Returns: (prediction_id, alert_message)
    """
    db = SessionLocal()
    prediction_id = None
    alert_message = None

    try:
        pipe_id = pipe_id or sample_data.get('Pipe_ID', 'API_Input')
        location = location or sample_data.get('Location', 'Unknown')
        pressure = float(sample_data.get('Pressure', 0))
        flow = float(sample_data.get('Flow', 0))
        demand = float(sample_data.get('Demand', 0))

        # Save sensor data
        sensor = SensorData(
            pipe_id=pipe_id,
            location=location,
            pressure=pressure,
            flow=flow,
            demand=demand
        )
        db.add(sensor)

        # Generate alert message based on risk
        if risk_level == "HIGH":
            alert_message = "URGENT: Schedule immediate inspection and repair"
        elif risk_level == "MEDIUM":
            alert_message = "PRIORITY: Plan inspection in the next maintenance cycle"
        else:
            alert_message = None

        # Save complete prediction record
        prediction = Predictions(
            pipe_id=pipe_id,
            location=location,
            pressure=pressure,
            flow=flow,
            demand=demand,
            probability=float(probability),
            status='Leak' if risk_level in ('HIGH', 'MEDIUM') else 'Normal',
            risk_level=risk_level,
            alert_message=alert_message,
        )
        db.add(prediction)
        db.flush()  # Get the ID before commit
        prediction_id = prediction.id

        # Save alert if HIGH or MEDIUM
        if risk_level in ('HIGH', 'MEDIUM'):
            alert = Alerts(
                pipe_id=pipe_id,
                risk_level=risk_level,
                probability=float(probability),
                recommended_action=alert_message or "PRIORITY: Review and plan maintenance"
            )
            db.add(alert)

        db.commit()

    except Exception as e:
        db.rollback()
        print(f"DB Error: {e}")
        raise

    finally:
        db.close()

    return prediction_id, alert_message


def predict_leak(sample_data, pipe_id=None, location=None):
    """
    Single prediction with complete context capture.
    Returns: dictionary with prediction ID + all monitoring details.
    """
    try:
        iso, rf = _load_models()

        sample_df = pd.DataFrame([sample_data])

        anomaly = iso.predict(sample_df[config.FEATURE_COLUMNS])[0]
        prob = rf.predict_proba(sample_df[config.FEATURE_COLUMNS])[0][1]
        prediction = rf.predict(sample_df[config.FEATURE_COLUMNS])[0]

        prob = min(prob, config.MAX_PREDICTION_PROBABILITY)

        # Final decision
        if prediction == 1 or anomaly == -1:
            status = "Leak"
        else:
            status = "Normal"

        # Risk level
        risk_level = config.get_risk_level(prob)

        # Save complete record to DB and get prediction ID
        pred_id, alert_msg = save_to_db(sample_data, risk_level, prob, pipe_id=pipe_id, location=location)

        return {
            "prediction_id": pred_id,
            "status": status,
            "risk_level": risk_level,
            "probability": float(prob),
            "pipe_id": pipe_id or sample_data.get('Pipe_ID', 'API_Input'),
            "location": location or sample_data.get('Location', 'Unknown'),
            "pressure": float(sample_data.get('Pressure', 0)),
            "flow": float(sample_data.get('Flow', 0)),
            "demand": float(sample_data.get('Demand', 0)),
            "alert_message": alert_msg,
        }

    except Exception as e:
        print(f"ERROR: Prediction failed: {e}")
        raise


def predict_leak_batch(data_df):
    try:
        iso, rf = _load_models()

        X = data_df[config.FEATURE_COLUMNS]
        probabilities = rf.predict_proba(X)[:, 1]
        probabilities = probabilities.clip(max=config.MAX_PREDICTION_PROBABILITY)

        return probabilities

    except Exception as e:
        print(f"ERROR: Batch prediction failed: {e}")
        raise