import pandas as pd
import config

def preprocess_data():
    try:
        df = pd.read_csv(str(config.RAW_DATA_FILE))
    except FileNotFoundError:
        print("ERROR: Raw data file not found. Please run data generation first.")
        raise
    except Exception as e:
        print(f"ERROR: Failed to load raw data: {e}")
        raise
    
    try:
        # Convert Timestamp to datetime for temporal features
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        
        # Existing features: Pressure and Flow changes
        df['Pressure_Change'] = df.groupby('Pipe_ID')['Pressure'].diff().fillna(0)
        df['Flow_Change'] = df.groupby('Pipe_ID')['Flow'].diff().fillna(0)
        
        # ===================================
        # TEMPORAL FEATURES (NEW)
        # ===================================
        
        # 1. Rolling mean of Pressure (6-hour window)
        df['Pressure_RollingMean'] = (
            df.groupby('Pipe_ID')['Pressure']
            .transform(lambda x: x.rolling(window=6, min_periods=1).mean())
        )
        
        # 2. Rolling std of Pressure (6-hour window)
        df['Pressure_RollingStd'] = (
            df.groupby('Pipe_ID')['Pressure']
            .transform(lambda x: x.rolling(window=6, min_periods=1).std())
        ).fillna(0)  # Fill NaN for first few rows
        
        # 3. Rolling mean of Flow (6-hour window)
        df['Flow_RollingMean'] = (
            df.groupby('Pipe_ID')['Flow']
            .transform(lambda x: x.rolling(window=6, min_periods=1).mean())
        )
        
        # 4. Pressure/Demand ratio (avoid division by zero)
        df['Pressure_Demand_Ratio'] = df['Pressure'] / (df['Demand'] + 1e-6)
        
        # 5. Hour of day feature (0-23)
        df['Hour_of_Day'] = df['Timestamp'].dt.hour
        
        # ===================================
        # Save processed data
        # ===================================
        config.ensure_directories()
        df.to_csv(str(config.PROCESSED_DATA_FILE), index=False)
        
        print(f"Preprocessing completed: {len(df)} records processed")
        print(f"Features created: Pressure_Change, Flow_Change, Pressure_RollingMean, Pressure_RollingStd, Flow_RollingMean, Pressure_Demand_Ratio, Hour_of_Day")
    
    except KeyError as e:
        print(f"ERROR: Missing required column in data: {e}")
        raise
    except Exception as e:
        print(f"ERROR: Preprocessing failed: {e}")
        raise

if __name__ == "__main__":
    preprocess_data()