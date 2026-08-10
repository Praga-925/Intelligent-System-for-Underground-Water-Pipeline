from src.data_generation import generate_data
from src.preprocessing import preprocess_data
from src.train_model import train_models
from src.predict import predict_leak_batch, validate_sensor_data
from src.visualize_map import create_network_map

import pandas as pd
import config
import logging
from logger_config import setup_logging
from db import SessionLocal, init_db
from models import Alerts

# Set up logging
logger = setup_logging()


def _sync_alerts_to_db(alerts_df):
    """Append pipeline risk rows to PostgreSQL history; returns inserted row count."""
    db = SessionLocal()
    try:
        # Ensure tables exist when pipeline is run directly from CLI.
        init_db()

        inserted = 0
        for _, row in alerts_df.iterrows():
            db.add(
                Alerts(
                    pipe_id=str(row.get("Pipe_ID", "UNKNOWN")),
                    risk_level=str(row.get("Risk_Level", "HIGH")),
                    probability=float(row.get("Probability", 0.0)),
                    recommended_action=str(
                        row.get(
                            "Recommended_Action",
                            "URGENT: Schedule immediate inspection and repair",
                        )
                    ),
                )
            )
            inserted += 1

        db.commit()
        return inserted
    except Exception as exc:
        db.rollback()
        logger.warning(f"Alert DB sync skipped due to DB error: {exc}")
        return 0
    finally:
        db.close()


def run_pipeline():
    logger.info("=" * 60)
    logger.info("WaterGuard Chennai Pipeline - Starting")
    logger.info("=" * 60)
    
    try:
        # Step 1: Generate synthetic data
        logger.info("[1/4] Generating synthetic sensor data...")
        generate_data()
        logger.info("Data generation completed successfully")

        # Step 2: Preprocess
        logger.info("[2/4] Preprocessing data...")
        preprocess_data()
        logger.info("Data preprocessing completed successfully")

        # Step 3: Train models
        logger.info("[3/4] Training models (Isolation Forest + Random Forest)...")
        train_models()
        logger.info("Model training completed successfully")

        # Step 4: Network Monitoring (Realistic Logic)
        logger.info(f"[4/4] Running network-wide leak monitoring (Last {config.MONITORING_WINDOW_HOURS} Hours)...")

        # Load processed data
        df = pd.read_csv(str(config.PROCESSED_DATA_FILE))
        logger.debug(f"Loaded {len(df)} records from processed data")

        # Convert timestamp
        df["Timestamp"] = pd.to_datetime(df["Timestamp"])

        # Get latest available time
        latest_time = df["Timestamp"].max()
        logger.debug(f"Latest timestamp in data: {latest_time}")

        # Window-based filtering (configurable monitoring window)
        window_start = latest_time - pd.Timedelta(hours=config.MONITORING_WINDOW_HOURS)
        window_df = df[df["Timestamp"] >= window_start]
        logger.debug(f"Filtered to {len(window_df)} records in monitoring window")

        # Unique pipeline zones
        pipes = window_df["Pipe_ID"].unique()
        logger.info(f"Analyzing {len(pipes)} pipeline zones")

        high_risk_pipes = []
        risk_records = []  # Collect LOW/MEDIUM/HIGH risk results for all pipes

        logger.info("-" * 60)
        logger.info(f"Network Risk Status (Last {config.MONITORING_WINDOW_HOURS} Hours)")
        logger.info("-" * 60)

        for pipe_id in pipes:
            pipe_data = window_df[window_df["Pipe_ID"] == pipe_id]

            # ===================================
            # SENSOR VALIDATION
            # ===================================
            valid_mask, issues = validate_sensor_data(pipe_data)
            invalid_count = (~valid_mask).sum()
            
            if invalid_count > 0:
                logger.warning(f"{pipe_id}: {invalid_count} invalid readings detected")
                for issue_type, count in issues.items():
                    if count > 0:
                        logger.debug(f"  - {issue_type}: {count} readings")
            
            # Filter to valid data only for prediction
            pipe_data_valid = pipe_data[valid_mask]
            
            # Skip if no valid data
            if len(pipe_data_valid) == 0:
                logger.error(f"{pipe_id}: No valid sensor data available - skipping analysis")
                risk_records.append({
                    "Pipe_ID": pipe_id,
                    "Risk_Level": "LOW",
                    "Probability": 0.0,
                    "Recommended_Action": "DATA QUALITY CHECK: Verify sensor health and recalibrate",
                    "Window_Start": window_start,
                    "Window_End": latest_time,
                    "Evaluated_At": pd.Timestamp.now(),
                })
                continue

            # ===================================
            # BATCH PREDICTION (VECTORIZED)
            # ===================================
            # Predict all readings for this pipe at once - much faster than row-by-row
            risk_values = predict_leak_batch(pipe_data_valid)
            
            # Calculate composite risk components (vectorized operations)
            max_risk = float(risk_values.max())
            avg_risk = float(risk_values.mean())
            total_readings = len(risk_values)
            high_risk_count = int((risk_values > config.RISK_THRESHOLD_HIGH).sum())
            high_risk_percentage = high_risk_count / total_readings

            # Composite risk score (weighted combination)
            # 50% max risk - captures critical spikes
            # 30% average risk - captures overall trend
            # 20% high-risk percentage - captures persistence
            composite_risk = (
                0.50 * max_risk + 
                0.30 * avg_risk + 
                0.20 * high_risk_percentage
            )
            
            composite_risk = round(composite_risk, 2)
            risk_level = config.get_risk_level(composite_risk)

            if risk_level == "HIGH":
                recommended_action = "URGENT: Schedule immediate inspection and repair"
            elif risk_level == "MEDIUM":
                recommended_action = "PRIORITY: Plan inspection in the next maintenance cycle"
            else:
                recommended_action = "NORMAL: Continue routine monitoring"

            risk_records.append({
                "Pipe_ID": pipe_id,
                "Risk_Level": risk_level,
                "Probability": composite_risk,
                "Recommended_Action": recommended_action,
                "Window_Start": window_start,
                "Window_End": latest_time,
                "Evaluated_At": pd.Timestamp.now(),
            })

            # Log with appropriate level based on risk
            log_msg = f"{pipe_id} → Risk: {composite_risk:.2f} ({risk_level}) [Max: {max_risk:.2f}, Avg: {avg_risk:.2f}, High%: {high_risk_percentage:.1%}]"
            if risk_level == "HIGH":
                logger.warning(log_msg)
            else:
                logger.info(log_msg)

            # Only medium/high risk shown on map
            if composite_risk > config.MAP_RISK_THRESHOLD:
                high_risk_pipes.append((pipe_id, composite_risk))

        # Save risk records for all analyzed pipes
        if risk_records:
            alerts_df = pd.DataFrame(risk_records)
            config.ensure_directories()
            file_exists = config.ALERTS_FILE.exists()
            alerts_df.to_csv(
                str(config.ALERTS_FILE),
                mode="a",
                header=not file_exists,
                index=False,
            )

            risk_counts = alerts_df["Risk_Level"].value_counts().to_dict()
            logger.info(f"Risk summary appended to: {config.ALERTS_FILE}")
            logger.info(
                "Risk distribution: "
                f"HIGH={risk_counts.get('HIGH', 0)}, "
                f"MEDIUM={risk_counts.get('MEDIUM', 0)}, "
                f"LOW={risk_counts.get('LOW', 0)}"
            )

            high_count = int(risk_counts.get("HIGH", 0))
            if high_count > 0:
                logger.critical(f"⚠️  MAINTENANCE ALERT: {high_count} pipe(s) require immediate attention!")

            synced_rows = _sync_alerts_to_db(alerts_df)
            if synced_rows > 0:
                logger.info(f"Synced {synced_rows} risk row(s) to PostgreSQL")
        
        # Create network map
        if high_risk_pipes:
            create_network_map(high_risk_pipes)
            logger.info(f"Network map saved at: {config.NETWORK_MAP_FILE}")
            logger.info(f"Found {len(high_risk_pipes)} pipe(s) with elevated risk")
        else:
            logger.info("No significant leaks detected in the network")

        logger.info("=" * 60)
        logger.info("Pipeline Completed Successfully")
        logger.info("=" * 60)
    
    except FileNotFoundError as e:
        logger.error(f"Required file not found: {e}")
        logger.error("Please ensure all data files are in place and previous steps completed successfully")
        return False
    except KeyError as e:
        logger.error(f"Missing required data column: {e}")
        logger.error("Data format may be corrupted. Please regenerate the dataset")
        return False
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}", exc_info=True)
        logger.error("Check the error message above for details")
        return False
    
    return True


if __name__ == "__main__":
    try:
        success = run_pipeline()
        if not success:
            logger.warning("Pipeline completed with errors")
            exit(1)
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        exit(0)
    except Exception as e:
        logger.critical(f"FATAL ERROR: {e}", exc_info=True)
        exit(1)