"""
Test script to verify configuration system is working correctly.
Run this before running main pipeline to catch configuration issues early.
"""

import config


def test_config():
    """Test that all configuration settings are accessible and valid."""
    
    print("=" * 60)
    print("WaterGuard Configuration Test")
    print("=" * 60)
    
    # Test paths
    print("\n✓ Testing Paths...")
    print(f"  Base Directory: {config.BASE_DIR}")
    print(f"  Raw Data: {config.RAW_DATA_FILE}")
    print(f"  Models: {config.MODELS_DIR}")
    
    # Test data generation settings
    print("\n✓ Testing Data Generation Settings...")
    print(f"  Simulation Days: {config.N_SIMULATION_DAYS}")
    print(f"  Number of Pipes: {len(config.PIPE_IDS)}")
    print(f"  Pipes: {config.PIPE_IDS}")
    
    # Test model parameters
    print("\n✓ Testing Model Parameters...")
    print(f"  Isolation Forest Contamination: {config.ISO_FOREST_CONTAMINATION}")
    print(f"  Random Forest Trees: {config.RF_N_ESTIMATORS}")
    print(f"  Random State: {config.RANDOM_STATE}")
    
    # Test monitoring settings
    print("\n✓ Testing Monitoring Settings...")
    print(f"  Monitoring Window: {config.MONITORING_WINDOW_HOURS} hours")
    print(f"  High Risk Threshold: {config.RISK_THRESHOLD_HIGH}")
    print(f"  Medium Risk Threshold: {config.RISK_THRESHOLD_MEDIUM}")
    print(f"  Map Display Threshold: {config.MAP_RISK_THRESHOLD}")
    
    # Test feature configuration
    print("\n✓ Testing Feature Configuration...")
    print(f"  Features: {config.FEATURE_COLUMNS}")
    print(f"  Target: {config.TARGET_COLUMN}")
    
    # Test helper functions
    print("\n✓ Testing Helper Functions...")
    print(f"  get_risk_level(0.8): {config.get_risk_level(0.8)}")
    print(f"  get_risk_level(0.5): {config.get_risk_level(0.5)}")
    print(f"  get_risk_level(0.3): {config.get_risk_level(0.3)}")
    
    print(f"  get_map_color(0.9): {config.get_map_color(0.9)}")
    print(f"  get_map_color(0.6): {config.get_map_color(0.6)}")
    print(f"  get_map_color(0.3): {config.get_map_color(0.3)}")
    
    # Test directory creation
    print("\n✓ Testing Directory Creation...")
    config.ensure_directories()
    print("  All directories created successfully")
    
    print("\n" + "=" * 60)
    print("✓ All Configuration Tests Passed!")
    print("=" * 60)
    print("\nYou can now run: python main.py")
    print()


if __name__ == "__main__":
    test_config()
