from typing import Any, Dict, List
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import config
from main import run_pipeline
from src.predict import predict_leak

# DB imports
from db import init_db, SessionLocal
from models import Alerts, Predictions, SensorData


app = FastAPI(title="WaterGuard API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).parent / "frontend"
FRONTEND_DIST_DIR = FRONTEND_DIR / "dist"
if FRONTEND_DIR.exists():
    app.mount("/frontend", StaticFiles(directory=str(FRONTEND_DIR)), name="frontend")

if FRONTEND_DIST_DIR.exists():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/dashboard/assets", StaticFiles(directory=str(assets_dir)), name="dashboard-assets")

MAPS_DIR = Path(config.OUTPUTS_MAPS)
if MAPS_DIR.exists():
    app.mount("/maps", StaticFiles(directory=str(MAPS_DIR)), name="maps")


def _read_alerts_csv() -> pd.DataFrame:
    if not config.ALERTS_FILE.exists():
        return pd.DataFrame()

    df = pd.read_csv(str(config.ALERTS_FILE))
    if df.empty:
        return df

    for col in ["Evaluated_At", "Window_Start", "Window_End"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    return df


def _compute_pipe_health(risk_level: str, probability: float, pressure: float) -> str:
    risk_level = (risk_level or "LOW").upper()
    probability = float(probability or 0.0)
    pressure = float(pressure or 0.0)

    if risk_level == "HIGH" or probability >= 0.7:
        return "CRITICAL"
    if risk_level == "MEDIUM" or probability >= 0.35:
        return "WATCH"
    if pressure >= config.PRESSURE_MAX * 0.9:
        return "WATCH"
    return "HEALTHY"


def _enrich_prediction_features(sample_data: Dict[str, Any], pipe_id: str | None) -> Dict[str, Any]:
    """Fill derived features from recent processed history when available."""
    if not pipe_id:
        return sample_data

    try:
        processed_df = pd.read_csv(str(config.PROCESSED_DATA_FILE))
        processed_df["Timestamp"] = pd.to_datetime(processed_df["Timestamp"], errors="coerce")
        pipe_data = processed_df[processed_df["Pipe_ID"] == pipe_id].sort_values("Timestamp")
    except Exception:
        return sample_data

    if pipe_data.empty:
        return sample_data

    recent = pipe_data.tail(6)
    recent_pressure = recent["Pressure"].astype(float)
    recent_flow = recent["Flow"].astype(float)

    last_pressure = float(recent_pressure.iloc[-1])
    prev_pressure = float(recent_pressure.iloc[-2]) if len(recent_pressure) > 1 else last_pressure
    last_flow = float(recent_flow.iloc[-1])
    prev_flow = float(recent_flow.iloc[-2]) if len(recent_flow) > 1 else last_flow

    pressure = float(sample_data.get("Pressure", last_pressure))
    demand = float(sample_data.get("Demand", 0.0))

    def _needs_fill(value: Any) -> bool:
        if value is None:
            return True
        if isinstance(value, (int, float)) and value == 0:
            return True
        return False

    if _needs_fill(sample_data.get("Pressure_Change")):
        sample_data["Pressure_Change"] = last_pressure - prev_pressure
    if _needs_fill(sample_data.get("Flow_Change")):
        sample_data["Flow_Change"] = last_flow - prev_flow
    if _needs_fill(sample_data.get("Pressure_RollingMean")):
        sample_data["Pressure_RollingMean"] = float(recent_pressure.mean())
    if _needs_fill(sample_data.get("Pressure_RollingStd")):
        sample_data["Pressure_RollingStd"] = float(recent_pressure.std() or 0.0)
    if _needs_fill(sample_data.get("Flow_RollingMean")):
        sample_data["Flow_RollingMean"] = float(recent_flow.mean())
    if _needs_fill(sample_data.get("Pressure_Demand_Ratio")):
        sample_data["Pressure_Demand_Ratio"] = pressure / (demand + 1e-6)

    last_ts = recent["Timestamp"].iloc[-1]
    hour_of_day = int(last_ts.hour) if pd.notna(last_ts) else int(pd.Timestamp.now().hour)
    if _needs_fill(sample_data.get("Hour_of_Day")):
        sample_data["Hour_of_Day"] = hour_of_day

    return sample_data


def _sync_alerts_csv_to_db() -> int:
    """Sync latest alerts CSV into DB and return inserted row count."""
    if not config.ALERTS_FILE.exists():
        return 0

    alerts_df = pd.read_csv(str(config.ALERTS_FILE))
    if alerts_df.empty:
        return 0

    db = SessionLocal()
    try:
        # Keep only latest pipeline alerts in DB to avoid duplicates across runs.
        db.query(Alerts).delete()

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
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


# 🔥 Startup: Initialize DB
@app.on_event("startup")
def startup_event():
    try:
        init_db()
    except Exception as exc:
        print(f"Warning: DB init failed: {exc}")


# 🔹 Request Model
class PredictRequest(BaseModel):
    # Sensor data
    Pressure: float
    Flow: float
    Demand: float
    Pressure_Change: float
    Flow_Change: float
    Pressure_RollingMean: float
    Pressure_RollingStd: float
    Flow_RollingMean: float
    Pressure_Demand_Ratio: float
    Hour_of_Day: int = Field(..., ge=0, le=23)
    # Context
    Pipe_ID: str = Field(default="Unknown", description="Pipeline identifier")
    Location: str = Field(default="Unknown", description="Area or zone")


# 🔹 Health Check
@app.get("/")
def health_check():
    return {
        "status": "ok",
        "service": "WaterGuard API",
        "message": "API is running"
    }


@app.get("/dashboard", include_in_schema=False)
def dashboard_page():
    index_file = FRONTEND_DIST_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(
            status_code=404,
            detail="Frontend build not found. Run 'npm install' and 'npm run build' in frontend folder.",
        )
    return FileResponse(str(index_file))


@app.get("/dashboard/{full_path:path}", include_in_schema=False)
def dashboard_spa_fallback(full_path: str):
    candidate = FRONTEND_DIST_DIR / full_path
    if candidate.exists() and candidate.is_file():
        return FileResponse(str(candidate))

    index_file = FRONTEND_DIST_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))

    raise HTTPException(
        status_code=404,
        detail="Frontend build not found. Run 'npm install' and 'npm run build' in frontend folder.",
    )


@app.get("/network-map")
def network_map_page():
    if not config.NETWORK_MAP_FILE.exists():
        raise HTTPException(status_code=404, detail="Network map not found. Run pipeline first.")
    return FileResponse(str(config.NETWORK_MAP_FILE))


@app.get("/risk-summary")
def risk_summary() -> Dict[str, Any]:
    df = _read_alerts_csv()
    if df.empty:
        return {
            "count": 0,
            "latest_snapshot": [],
            "risk_distribution": {"HIGH": 0, "MEDIUM": 0, "LOW": 0},
            "message": "No alert history found. Run pipeline first.",
        }

    latest_per_pipe = (
        df.sort_values("Evaluated_At")
        .groupby("Pipe_ID", as_index=False)
        .tail(1)
        .sort_values("Pipe_ID")
    )

    risk_counts = latest_per_pipe["Risk_Level"].value_counts().to_dict()
    trend = (
        df.groupby("Pipe_ID", as_index=False)
        .agg(avg_probability=("Probability", "mean"), max_probability=("Probability", "max"))
        .sort_values("Pipe_ID")
    )

    return {
        "count": int(len(df)),
        "latest_snapshot": latest_per_pipe.assign(
            Evaluated_At=latest_per_pipe["Evaluated_At"].astype(str),
            Window_Start=latest_per_pipe["Window_Start"].astype(str),
            Window_End=latest_per_pipe["Window_End"].astype(str),
        ).to_dict(orient="records"),
        "risk_distribution": {
            "HIGH": int(risk_counts.get("HIGH", 0)),
            "MEDIUM": int(risk_counts.get("MEDIUM", 0)),
            "LOW": int(risk_counts.get("LOW", 0)),
        },
        "pipe_trends": trend.to_dict(orient="records"),
    }


@app.get("/pipe-details/{pipe_id}")
def pipe_details(pipe_id: str) -> Dict[str, Any]:
    alerts_df = _read_alerts_csv()
    if alerts_df.empty:
        raise HTTPException(status_code=404, detail="No alert history found. Run pipeline first.")

    pipe_alerts = alerts_df[alerts_df["Pipe_ID"] == pipe_id].sort_values("Evaluated_At")
    if pipe_alerts.empty:
        raise HTTPException(status_code=404, detail=f"No records found for pipe {pipe_id}")

    latest_alert = pipe_alerts.iloc[-1]

    try:
        processed_df = pd.read_csv(str(config.PROCESSED_DATA_FILE))
        processed_df["Timestamp"] = pd.to_datetime(processed_df["Timestamp"], errors="coerce")
        pipe_data = processed_df[processed_df["Pipe_ID"] == pipe_id].sort_values("Timestamp")
    except Exception:
        pipe_data = pd.DataFrame()

    latest_sensor = {}
    pressure_stats = {}
    flow_stats = {}
    burst_risk = "LOW"
    burst_reason = "No immediate burst indicators from available data"

    if not pipe_data.empty:
        last_row = pipe_data.iloc[-1]
        latest_sensor = {
            "timestamp": str(last_row.get("Timestamp", "")),
            "pressure": float(last_row.get("Pressure", 0.0)),
            "flow": float(last_row.get("Flow", 0.0)),
            "demand": float(last_row.get("Demand", 0.0)),
            "temperature": None,
        }

        pressure_stats = {
            "avg": float(pipe_data["Pressure"].mean()),
            "min": float(pipe_data["Pressure"].min()),
            "max": float(pipe_data["Pressure"].max()),
            "max_time": str(pipe_data.loc[pipe_data["Pressure"].idxmax(), "Timestamp"]),
        }
        flow_stats = {
            "avg": float(pipe_data["Flow"].mean()),
            "min": float(pipe_data["Flow"].min()),
            "max": float(pipe_data["Flow"].max()),
            "max_time": str(pipe_data.loc[pipe_data["Flow"].idxmax(), "Timestamp"]),
        }

        latest_pressure = latest_sensor["pressure"]
        if latest_pressure >= config.PRESSURE_MAX * 0.9:
            burst_risk = "HIGH"
            burst_reason = "Pressure is close to configured maximum safe pressure"
        elif latest_pressure >= config.PRESSURE_MAX * 0.8:
            burst_risk = "MEDIUM"
            burst_reason = "Pressure is elevated; monitor for spike conditions"

    health = _compute_pipe_health(
        str(latest_alert.get("Risk_Level", "LOW")),
        float(latest_alert.get("Probability", 0.0)),
        float(latest_sensor.get("pressure", 0.0)),
    )

    history = pipe_alerts.tail(20).copy()
    history["Evaluated_At"] = history["Evaluated_At"].astype(str)

    return {
        "pipe_id": pipe_id,
        "current": {
            "risk_level": str(latest_alert.get("Risk_Level", "LOW")),
            "probability": float(latest_alert.get("Probability", 0.0)),
            "recommended_action": str(latest_alert.get("Recommended_Action", "")),
            "evaluated_at": str(latest_alert.get("Evaluated_At", "")),
        },
        "pipe_health": health,
        "burst_risk": burst_risk,
        "burst_reason": burst_reason,
        "latest_sensor": latest_sensor,
        "pressure_stats": pressure_stats,
        "flow_stats": flow_stats,
        "temperature_note": "Temperature sensor data is not available in current dataset.",
        "history": history.to_dict(orient="records"),
    }


# 🔹 Run Pipeline
@app.post("/run-pipeline")
def run_main_pipeline():
    try:
        success = run_pipeline()
        if not success:
            raise HTTPException(status_code=500, detail="Pipeline failed")

        return {
            "success": True,
            "message": "Pipeline completed successfully",
            "alerts_synced_to_db": "Handled by pipeline sync",
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# 🔥 UPDATED: Predict endpoint (full monitoring)
@app.post("/predict")
def predict(request: PredictRequest):
    try:
        data_dict = request.model_dump()
        pipe_id = data_dict.pop('Pipe_ID')
        location = data_dict.pop('Location')

        data_dict = _enrich_prediction_features(data_dict, pipe_id)

        result = predict_leak(data_dict, pipe_id=pipe_id, location=location)

        return {
            "success": True,
            "data": result
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=400,
            detail="Models not found. Run /run-pipeline first."
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


# 🔥 UPDATED: Alerts from DB
@app.get("/alerts")
def get_alerts():
    db = SessionLocal()
    try:
        alerts = db.query(Alerts).all()

        return {
            "count": len(alerts),
            "alerts": [
                {
                    "id": a.id,
                    "pipe_id": a.pipe_id,
                    "risk_level": a.risk_level,
                    "probability": a.probability,
                    "recommended_action": a.recommended_action,
                    "created_at": a.created_at,
                }
                for a in alerts
            ]
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        db.close()


# 🔥 NEW: Predictions endpoint
@app.get("/predictions")
def get_predictions():
    db = SessionLocal()
    try:
        data = db.query(Predictions).all()

        return {
            "count": len(data),
            "predictions": [
                {
                    "id": p.id,
                    "pipe_id": p.pipe_id,
                    "status": p.status,
                    "risk_level": p.risk_level,
                    "probability": p.probability,
                    "timestamp": p.timestamp,
                }
                for p in data
            ]
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    finally:
        db.close()


# 🔥 NEW: History endpoint with filtering
@app.get("/history")
def get_prediction_history(
    pipe_id: str = None,
    location: str = None,
    risk_level: str = None,
    limit: int = 100
):
    """
    Fetch prediction history with optional filtering.
    
    Query params:
    - pipe_id: Filter by pipeline ID (e.g., 'Pipe_A')
    - location: Filter by location/area
    - risk_level: Filter by HIGH/MEDIUM/LOW
    - limit: Max records to return (default 100)
    """
    db = SessionLocal()
    try:
        query = db.query(Predictions).order_by(Predictions.timestamp.desc())

        if pipe_id:
            query = query.filter(Predictions.pipe_id == pipe_id)
        if location:
            query = query.filter(Predictions.location == location)
        if risk_level:
            query = query.filter(Predictions.risk_level == risk_level)

        records = query.limit(limit).all()

        return {
            "count": len(records),
            "filters": {
                "pipe_id": pipe_id,
                "location": location,
                "risk_level": risk_level,
                "limit": limit
            },
            "history": [
                {
                    "id": r.id,
                    "timestamp": r.timestamp,
                    "pipe_id": r.pipe_id,
                    "location": r.location,
                    "pressure": r.pressure,
                    "flow": r.flow,
                    "demand": r.demand,
                    "status": r.status,
                    "risk_level": r.risk_level,
                    "probability": r.probability,
                    "alert_message": r.alert_message,
                }
                for r in records
            ]
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        db.close()


# 🔥 NEW: Sensor Data endpoint
@app.get("/sensor-data")
def get_sensor_data():
    db = SessionLocal()
    try:
        data = db.query(SensorData).all()

        return {
            "count": len(data),
            "sensor_data": [
                {
                    "id": s.id,
                    "pipe_id": s.pipe_id,
                    "location": s.location,
                    "pressure": s.pressure,
                    "flow": s.flow,
                    "demand": s.demand,
                    "timestamp": s.timestamp,
                }
                for s in data
            ]
        }

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    finally:
        db.close()


# 🔹 Run server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api_server:app", host="0.0.0.0", port=8000, reload=True)