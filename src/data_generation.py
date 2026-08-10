import pandas as pd
import numpy as np
import config

def generate_data():
    try:
        # Use system randomness (different data each run)
        np.random.seed(None)

        pipes = config.PIPE_IDS
        records = []

        # Pipe aging / zone risk (from config)
        pipe_leak_risk = config.PIPE_LEAK_RISK

        # Track ongoing leaks (for persistence)
        active_leaks = {pipe: 0 for pipe in pipes}

        # -------- Dynamic Time Window --------
        # Simulate last N days and include the current hour as the latest record.
        end_time = pd.Timestamp.now().floor("h")
        total_hours = 24 * config.N_SIMULATION_DAYS
        start_time = end_time - pd.Timedelta(hours=total_hours - 1)
        timestamps = pd.date_range(start=start_time, end=end_time, freq="h")

        for pipe in pipes:

            # Pipe-specific baseline characteristics
            pipe_pressure_offset = np.random.uniform(-2, 2)
            pipe_flow_offset = np.random.uniform(-1, 1)

            for time in timestamps:
                hour = time.hour

                # -------------------------
                # Indian Demand Pattern
                # -------------------------
                if 6 <= hour <= 9 or 18 <= hour <= 22:
                    demand = np.random.normal(20, 3)  # Peak
                elif 0 <= hour <= 4:
                    demand = np.random.normal(5, 1)   # Very low night usage
                else:
                    demand = np.random.normal(10, 2)

                # Small daily variation
                demand += np.random.normal(0, 0.5)

                # -------------------------
                # Base Pressure & Flow
                # -------------------------
                pressure = config.BASE_PRESSURE - (demand * 0.5) + pipe_pressure_offset
                flow = demand + pipe_flow_offset

                # Night pressure increase
                if 0 <= hour <= 4:
                    pressure += np.random.uniform(3, 6)

                # Sensor noise (from config)
                pressure += np.random.normal(0, config.PRESSURE_SENSOR_NOISE)
                flow += np.random.normal(0, config.FLOW_SENSOR_NOISE)

                leak = 0

                # -------------------------
                # Persistent Leak Logic
                # -------------------------
                if active_leaks[pipe] > 0:
                    leak = 1
                    active_leaks[pipe] -= 1
                else:
                    hourly_prob = pipe_leak_risk[pipe] / 24

                    if np.random.rand() < hourly_prob:
                        duration = np.random.randint(config.LEAK_DURATION_MIN, config.LEAK_DURATION_MAX)
                        active_leaks[pipe] = duration
                        leak = 1

                # -------------------------
                # Leak Impact (from config)
                # -------------------------
                if leak == 1:
                    pressure -= np.random.uniform(config.LEAK_PRESSURE_DROP_MIN, config.LEAK_PRESSURE_DROP_MAX)
                    flow += np.random.uniform(config.LEAK_FLOW_INCREASE_MIN, config.LEAK_FLOW_INCREASE_MAX)

                # Ensure realistic limits
                pressure = max(5, pressure)
                flow = max(1, flow)

                records.append([
                    time,
                    pipe,
                    pressure,
                    flow,
                    demand,
                    leak
                ])

        df = pd.DataFrame(records, columns=[
            "Timestamp",
            "Pipe_ID",
            "Pressure",
            "Flow",
            "Demand",
            "Leak_Status"
        ])

        config.ensure_directories()
        df.to_csv(str(config.RAW_DATA_FILE), index=False)

        print("Synthetic dataset generated:", df.shape)
        print("Leak ratio:", df['Leak_Status'].mean())
        print("Data time range:", df['Timestamp'].min(), "to", df['Timestamp'].max())
    
    except PermissionError as e:
        print(f"ERROR: Permission denied while creating data file: {e}")
        raise
    except Exception as e:
        print(f"ERROR: Data generation failed: {e}")
        raise


if __name__ == "__main__":
    generate_data()