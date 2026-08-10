# PostgreSQL Database Setup Guide

## Overview

WaterGuard now integrates PostgreSQL for persistent data storage. The application uses SQLAlchemy ORM for database operations without breaking existing pipeline logic.

## Prerequisites

1. **PostgreSQL Installation**
   - Windows: Download from [postgresql.org](https://www.postgresql.org/download/windows/)
   - macOS: `brew install postgresql`
   - Linux: `sudo apt-get install postgresql`

2. **Python Packages** (Already in requirements.txt)
   - sqlalchemy
   - psycopg2-binary

Install them:
```bash
pip install -r requirements.txt
```

## Database Setup

### 1. Start PostgreSQL Server

Windows:
```bash
# PostgreSQL typically runs as a service automatically
# Or start manually via Services app
```

macOS/Linux:
```bash
brew services start postgresql
# or
sudo service postgresql start
```

### 2. Create Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Inside psql shell, create database:
CREATE DATABASE waterguard;

# Exit psql:
\q
```

Or use single command:
```bash
psql -U postgres -c "CREATE DATABASE waterguard;"
```

### 3. Initialize Tables

Run the initialization script:
```bash
python init_database.py
```

Output should show:
```
Initializing WaterGuard PostgreSQL database...
✓ Database tables created successfully
```

## Configuration

### Update Database URL

Edit `config.py` and update `DATABASE_URL`:

```python
# Default (localhost)
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/waterguard"

# Custom host/port
DATABASE_URL = "postgresql://username:password@host:port/waterguard"
```

## Database Tables

### 1. sensor_data
Stores raw sensor readings.

```sql
id (primary key)
pipe_id (indexed)
pressure (float)
flow (float)
demand (float)
timestamp (datetime)
```

### 2. predictions
Stores leak prediction results.

```sql
id (primary key)
pipe_id (indexed)
probability (float, 0.0-1.0)
status (varchar, "Leak" or "Normal")
risk_level (varchar, "HIGH", "MEDIUM", "LOW")
timestamp (datetime)
```

### 3. alerts
Stores maintenance alerts.

```sql
id (primary key)
pipe_id (indexed)
risk_level (varchar)
probability (float)
recommended_action (text)
created_at (datetime)
acknowledged_at (datetime, nullable)
```

## Usage

### Option 1: API Server (Recommended)

The API will auto-initialize tables on startup:

```bash
python api_server.py
```

Then make requests to store/retrieve data.

### Option 2: Direct Python Code

```python
from db import SessionLocal
from models import SensorData, Predictions, Alerts

# Create session
db = SessionLocal()

# Add sensor reading
sensor = SensorData(
    pipe_id="Pipe_A",
    pressure=52.3,
    flow=18.2,
    demand=13.0
)
db.add(sensor)
db.commit()

# Query predictions
predictions = db.query(Predictions).filter_by(pipe_id="Pipe_A").all()
for pred in predictions:
    print(f"{pred.pipe_id}: {pred.status} ({pred.probability:.4f})")

db.close()
```

## Troubleshooting

### Error: "Cannot connect to PostgreSQL"

**Cause**: PostgreSQL server is not running.

**Solution**:
- Start PostgreSQL service
- Verify DATABASE_URL in config.py

### Error: "Database waterguard does not exist"

**Cause**: Database not created.

**Solution**:
```bash
psql -U postgres -c "CREATE DATABASE waterguard;"
python init_database.py
```

### Error: "psycopg2 not found"

**Cause**: Missing driver.

**Solution**:
```bash
pip install psycopg2-binary
```

### Existing Pipeline Still Works?

Yes. The database layer is optional and non-intrusive. Your existing `python main.py` will continue working without database integration.

## Next Steps

1. Add API endpoints to save predictions to database.
2. Add query endpoints to retrieve historical data.
3. Add frontend integration to display database metrics.

## Quick Reference

```bash
# Start everything
pip install -r requirements.txt
python init_database.py
python api_server.py

# Or keep using original pipeline
python main.py
```
