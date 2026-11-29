"""
Bi-weekly Cross-Sectional Signal Forecasting — Season 2, Cycle 1
Model: StableFactorEqualWeightPredictor
Specification: -F1, -F2, -F3 equal-weight, span 300, tilt removed, no soft band.
Author: Sachin Kumar (sachin23-an)
"""

import warnings
import numpy as np
import pandas as pd
from predictor import Predictor

warnings.filterwarnings("ignore")


class StableFactorEqualWeightPredictor(Predictor):
    """
    AlphaNova Season 2 Predictor: -F1, -F2, -F3 Equal-Weight.
    
    Model Details:
    1. Factors: Equal-weighted inverted valuation factors -csrank(F1), -csrank(F2), -csrank(F3).
    2. Smoothing: Causal exponential moving average with span=300 to suppress 5 bps transaction costs.
    3. Neutrality: Strict cross-sectional zero-beta de-meaning at every timestamp.
    4. Tilt: Expanding-mean tilt removed (natural signal levels).
    """

    def __init__(self, span: int = 300):
        self.span = span

    @staticmethod
    def _csrank(df: pd.DataFrame) -> pd.DataFrame:
        """Cross-sectional rank normalized to [-1, 1], NaN-aware per row."""
        r = df.rank(axis=1)
        n = df.notna().sum(axis=1).values.reshape(-1, 1)
        return (r - 0.5 * (n + 1)) / (0.5 * np.maximum(n - 1, 1))

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        """Passive factor model; parameters fixed a priori on historical research."""
        pass

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        """
        Generate cross-sectionally de-meaned predictions for each timestamp.
        """
        tickers = list(features["Feature.1"].columns)
        
        # Cross-sectional ranks of the three primary valuation factors
        r1 = self._csrank(features["Feature.1"][tickers])
        r2 = self._csrank(features["Feature.2"][tickers])
        r3 = self._csrank(features["Feature.3"][tickers])
        
        # Equal-weight inverted factors: (-r1 - r2 - r3) / 3.0
        raw = (-r1 - r2 - r3) / 3.0
        raw = raw.sub(raw.mean(axis=1), axis=0)
        
        # Causal EWM position smoothing (span=300) without expanding-mean tilt subtraction
        pred_matrix = raw.ewm(span=self.span, min_periods=1).mean()
        
        # Cross-sectional zero-beta de-meaning
        pred_matrix = pred_matrix.sub(pred_matrix.mean(axis=1), axis=0)
        
        return pred_matrix[tickers].fillna(0.0)
