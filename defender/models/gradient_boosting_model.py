import os
import sys
import pickle
import joblib
import numpy as np
from typing import Union

# Import from the official EMBER2024 package
from thrember import PEFeatureExtractor


class GradientBoostingAvModel:
    """
    Wrapper for the gradient boosting antivirus model that implements
    the required predict() interface for the Flask app.
    """
    
    def __init__(self, model_path: str):
        """
        Initialize the model by loading the pickle file.
        
        Args:
            model_path: Path to the gradient_boosting_model.pkl file
        """
        self.model_path = model_path
        self.model = self._load_model(model_path)
        self.feature_extractor = PEFeatureExtractor()
        
    def _load_model(self, path: str):
        """Load the model using joblib first, then pickle fallback"""
        try:
            return joblib.load(path)
        except Exception:
            with open(path, "rb") as f:
                return pickle.load(f)
    
    def _extract_features(self, bytez: bytes) -> np.ndarray:
        """Extract features from PE bytes using the feature extractor"""
        try:
            fv = self.feature_extractor.feature_vector(bytez)
            # Ensure 2D array (n_samples, n_features)
            return np.asarray(fv, dtype=np.float32).reshape(1, -1)
        except Exception as e:
            # If feature extraction fails, return a zero vector with expected dimensions
            # This is a failsafe - in production you might want to handle this differently
            print(f"Feature extraction failed: {e}")
            # Return a zero vector with a reasonable number of features (based on ember features)
            return np.zeros((1, 2381), dtype=np.float32)  # Approximate expected feature count
    
    def _predict_probability(self, X: np.ndarray) -> float:
        """Get malware probability from the model"""
        # LightGBM/sklearn models usually have predict_proba method
        if hasattr(self.model, "predict_proba"):
            proba = np.asarray(self.model.predict_proba(X))
            return float(proba[0, -1])  # Return probability of malicious class
        
        # Fallback to predict method (might return probabilities directly)
        out = np.asarray(self.model.predict(X))
        return float(out.ravel()[0])
    
    def predict(self, bytez: bytes) -> int:
        """
        Main prediction method required by Flask app.
        
        Args:
            bytez: Raw PE file bytes
            
        Returns:
            0 for benign, 1 for malicious
        """
        try:
            # Extract features
            X = self._extract_features(bytez)
            
            # Get malware probability
            p_malware = self._predict_probability(X)
            
            # Return binary classification (0.5 threshold)
            return 1 if p_malware >= 0.5 else 0
            
        except Exception as e:
            print(f"Prediction failed: {e}")
            # Default to benign in case of error (safer for AV)
            return 0
    
    def model_info(self) -> dict:
        """Return model information for the /model endpoint"""
        return {
            "name": "Gradient Boosting Antivirus Model",
            "model_path": self.model_path,
            "model_type": str(type(self.model).__name__),
            "features": "PE static analysis features",
            "threshold": 0.5
        }