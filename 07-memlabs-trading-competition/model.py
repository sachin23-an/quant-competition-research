import numpy as np
import pandas as pd

_history = []


def train_model(train_data: pd.DataFrame) -> None:
    """Reset causal price history; zero-parameter symmetric ensemble needs no drift fit."""
    global _history
    _history = []


def predict(row: pd.Series) -> int:
    """Symmetric majority vote of Mom(1), Mom(4), and 50-day Mean Reversion."""
    global _history
    price = float(row["c"])
    _history.append(price)
    if len(_history) > 60:
        _history = _history[-60:]

    n = len(_history)
    if n < 2:
        return 0

    def ret_sign(k: int) -> int:
        if n <= k or _history[-1 - k] == 0.0:
            return 0
        diff = price - _history[-1 - k]
        if diff > 0.0:
            return 1
        if diff < 0.0:
            return -1
        return 0

    s1 = ret_sign(1)
    s4 = ret_sign(4)
    s50 = ret_sign(50)

    vote = s1 + s4 - s50
    if vote > 0:
        return 1
    if vote < 0:
        return -1
    return 0
