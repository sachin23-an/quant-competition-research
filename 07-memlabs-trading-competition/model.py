import numpy as np
import pandas as pd

_history = []


def train_model(train_data: pd.DataFrame) -> None:
    """Reset causal price history; zero-drift 3-day linear signal needs no drift fit."""
    global _history
    _history = []


def predict(row: pd.Series) -> int:
    """Short-horizon zero-drift linear momentum/reversal: sign(2*r1 + r2 - r3)."""
    global _history
    price = float(row["c"])
    _history.append(price)
    if len(_history) > 10:
        _history = _history[-10:]

    n = len(_history)
    if n < 2:
        return 0

    def ret_k(k: int) -> float:
        if n <= k or _history[-1 - k] == 0.0:
            return 0.0
        return (price - _history[-1 - k]) / _history[-1 - k]

    score = 2.0 * ret_k(1) + ret_k(2) - ret_k(3)
    if score > 0.0:
        return 1
    if score < 0.0:
        return -1
    return 0
