import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import config
import logging

from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Get logger for this module
logger = logging.getLogger(__name__)


def train_models():
    try:
        # Load processed data
        logger.info("Loading processed data for model training...")
        df = pd.read_csv(str(config.PROCESSED_DATA_FILE))
        logger.info(f"Successfully loaded {len(df)} records")
    except FileNotFoundError:
        logger.error("Processed data not found. Please run preprocessing first")
        raise
    except Exception as e:
        logger.error(f"Failed to load processed data: {e}")
        raise
    
    try:
        features = config.FEATURE_COLUMNS

        # =========================
        # Data Information (for viva)
        # =========================
        total_samples = len(df)
        leak_cases = int(df[config.TARGET_COLUMN].sum())
        leak_ratio = df[config.TARGET_COLUMN].mean()
        
        logger.info(f"Dataset statistics:")
        logger.info(f"  Total samples: {total_samples}")
        logger.info(f"  Leak cases: {leak_cases}")
        logger.info(f"  Leak ratio: {leak_ratio:.4f}")

        # =========================
        # Isolation Forest (Anomaly Detection)
        # =========================
        logger.info("Training Isolation Forest for anomaly detection...")
        iso = IsolationForest(
            contamination=config.ISO_FOREST_CONTAMINATION,
            random_state=config.RANDOM_STATE
        )
        df['Anomaly'] = iso.fit_predict(df[features])
        logger.info("Isolation Forest training completed")

        # =========================
        # Random Forest (Leak Detection)
        # =========================
        logger.info("Preparing Random Forest classifier...")
        X = df[features]
        y = df[config.TARGET_COLUMN]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE, stratify=y
        )
        
        logger.info(f"Training set: {len(X_train)} samples")
        logger.info(f"Test set: {len(X_test)} samples")

        rf = RandomForestClassifier(
            n_estimators=config.RF_N_ESTIMATORS,
            max_depth=config.RF_MAX_DEPTH,
            class_weight='balanced',  # Handle imbalanced dataset
            random_state=config.RANDOM_STATE
        )

        logger.info(f"Training Random Forest with {config.RF_N_ESTIMATORS} trees (class_weight='balanced')...")
        rf.fit(X_train, y_train)
        logger.info("Random Forest training completed")

        # =========================
        # Cross-Validation (Model Robustness)
        # =========================
        logger.info("Performing 5-fold cross-validation for model robustness...")
        cv_scores = cross_val_score(
            rf, X, y, 
            cv=5, 
            scoring='f1',
            n_jobs=-1
        )
        
        cv_mean = cv_scores.mean()
        cv_std = cv_scores.std()
        
        logger.info(f"Cross-Validation Results (F1 Score):")
        logger.info(f"  Individual fold scores: {[f'{score:.4f}' for score in cv_scores]}")
        logger.info(f"  Mean F1 Score: {cv_mean:.4f}")
        logger.info(f"  Standard Deviation: {cv_std:.4f}")
        logger.info(f"  Score Range: [{cv_scores.min():.4f}, {cv_scores.max():.4f}]")

        # =========================
        # Train-Test Evaluation
        # =========================
        logger.info("Evaluating model on hold-out test set...")
        y_pred = rf.predict(X_test)
        acc = accuracy_score(y_test, y_pred)

        logger.info(f"Leak Detection Accuracy: {acc:.4f}")
        
        # Log classification report
        report = classification_report(y_test, y_pred)
        logger.info(f"Classification Report:\n{report}")

        # =========================
        # Confusion Matrix Plot
        # =========================
        logger.info("Generating confusion matrix plot...")
        cm = confusion_matrix(y_test, y_pred)

        config.ensure_directories()

        plt.figure(figsize=config.PLOT_FIGSIZE_SMALL)
        sns.heatmap(cm, annot=True, fmt='d', cmap=config.PLOT_COLORMAP,
                    xticklabels=['Normal','Leak'],
                    yticklabels=['Normal','Leak'])
        plt.xlabel("Predicted")
        plt.ylabel("Actual")
        plt.title("Confusion Matrix")
        plt.tight_layout()
        plt.savefig(str(config.CONFUSION_MATRIX_PLOT))
        plt.close()

        logger.info(f"Confusion matrix saved at {config.CONFUSION_MATRIX_PLOT}")

        # =========================
        # Feature Importance Plot
        # =========================
        logger.info("Generating feature importance plot...")
        importance = rf.feature_importances_
        feature_df = pd.DataFrame({
            'Feature': features,
            'Importance': importance
        }).sort_values(by='Importance', ascending=False)
        
        # Log top features
        logger.info("Top feature importances:")
        for _, row in feature_df.iterrows():
            logger.info(f"  {row['Feature']}: {row['Importance']:.4f}")

        plt.figure(figsize=config.PLOT_FIGSIZE_SMALL)
        sns.barplot(x='Importance', y='Feature', data=feature_df)
        plt.title("Feature Importance")
        plt.tight_layout()
        plt.savefig(str(config.FEATURE_IMPORTANCE_PLOT))
        plt.close()

        logger.info(f"Feature importance plot saved at {config.FEATURE_IMPORTANCE_PLOT}")

        # =========================
        # Save Models
        # =========================
        logger.info("Saving trained models...")
        config.ensure_directories()
        joblib.dump(iso, str(config.ISOLATION_FOREST_MODEL))
        joblib.dump(rf, str(config.RANDOM_FOREST_MODEL))

        logger.info(f"Isolation Forest model saved to {config.ISOLATION_FOREST_MODEL}")
        logger.info(f"Random Forest model saved to {config.RANDOM_FOREST_MODEL}")
        logger.info("Model training pipeline completed successfully")
    
    except KeyError as e:
        logger.error(f"Missing required feature in data: {e}")
        raise
    except ValueError as e:
        logger.error(f"Invalid data format for model training: {e}")
        raise
    except Exception as e:
        logger.error(f"Model training failed: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    # Set up logging if running standalone
    from logger_config import setup_logging
    setup_logging()
    train_models()