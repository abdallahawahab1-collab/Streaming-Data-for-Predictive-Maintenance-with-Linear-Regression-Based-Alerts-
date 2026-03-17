from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

def fit_axis_regressions(df: pd.DataFrame, axes: list[str]) -> tuple[dict, pd.DataFrame]:
    models: dict[str, LinearRegression] = {}
    rows = []
    X = df[["elapsed_seconds"]].values
    for axis in axes:
        model = LinearRegression()
        y = df[axis].values
        model.fit(X, y)
        pred = model.predict(X)
        resid = y - pred
        pos_resid = np.maximum(resid, 0)
        models[axis] = model
        rows.append({
            "axis": axis,
            "slope": float(model.coef_[0]),
            "intercept": float(model.intercept_),
            "residual_std": float(np.std(resid)),
            "positive_residual_std": float(np.std(pos_resid)),
            "residual_mean": float(np.mean(resid)),
            "residual_abs_p95": float(np.quantile(np.abs(resid), 0.95)),
            "residual_abs_p99": float(np.quantile(np.abs(resid), 0.99)),
            "positive_residual_p95": float(np.quantile(pos_resid, 0.95)),
            "positive_residual_p99": float(np.quantile(pos_resid, 0.99)),
            "residual_abs_max": float(np.max(np.abs(resid))),
            "r2": float(model.score(X, y)),
        })
    return models, pd.DataFrame(rows)

def score_regressions(df: pd.DataFrame, models: dict[str, LinearRegression], axes: list[str]) -> pd.DataFrame:
    scored = df.copy()
    X = scored[["elapsed_seconds"]].values
    for axis in axes:
        pred_col = f"{axis}_pred"
        resid_col = f"{axis}_residual"
        pos_col = f"{axis}_positive_residual"
        abs_col = f"{axis}_abs_residual"
        scored[pred_col] = models[axis].predict(X)
        scored[resid_col] = scored[axis] - scored[pred_col]
        scored[pos_col] = scored[resid_col].clip(lower=0)
        scored[abs_col] = scored[resid_col].abs()
    return scored
