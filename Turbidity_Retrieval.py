"""Apply the fitted YRD model to screened Sentinel-2 surface reflectance."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
MODEL = json.loads((ROOT / "Turbidity_Model.json").read_text())
FEATURES_16 = MODEL["features"]
BANDS = "pw_B2 pw_B3 pw_B4 pw_B5 pw_B6 pw_B7 pw_B8 pw_B8A pw_B11".split()


def construct_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    eps = 1e-6
    out["idx_B4_B3_ratio"] = out["pw_B4"] / (out["pw_B3"] + eps)
    out["idx_B4_B2_ratio"] = out["pw_B4"] / (out["pw_B2"] + eps)
    out["idx_B3_B2_ratio"] = out["pw_B3"] / (out["pw_B2"] + eps)
    out["idx_B6_B5_ratio"] = out["pw_B6"] / (out["pw_B5"] + eps)
    out["idx_B8_B4_ratio"] = out["pw_B8"] / (out["pw_B4"] + eps)
    out["idx_B11_B8_ratio"] = out["pw_B11"] / (out["pw_B8"] + eps)
    out["B5_minus_B4"] = out["pw_B5"] - out["pw_B4"]
    out["B6_minus_B5"] = out["pw_B6"] - out["pw_B5"]
    out["B7_minus_B5"] = out["pw_B7"] - out["pw_B5"]
    out["B11_minus_B8A"] = out["pw_B11"] - out["pw_B8A"]
    out["B8A_minus_B5"] = out["pw_B8A"] - out["pw_B5"]
    return out[FEATURES_16].copy()


def tree(node, x):
    if isinstance(node, list):
        feature, threshold, left, right = node
        return tree(left if float(x[feature]) <= threshold else right, x)
    return node


def predict(row):
    gate = MODEL["gate"]
    x = row.astype(np.float32)
    prob = sum(tree(t, x) for t in gate) / len(gate)
    low, high, correction = (
        sum(tree(t, row) for t in MODEL[key])
        for key in ("low", "high", "correction")
    )
    high += np.clip(correction, -0.30, 0.30)
    return max(0.0, np.expm1((1 - prob) * low + prob * high))


def retrieve(frame):
    bands = frame[BANDS].astype(float)
    if bands.empty or not np.isfinite(bands).all().all():
        raise ValueError("Provide finite reflectance values for all nine bands.")
    features = construct_features(bands).to_numpy()
    if not np.isfinite(features).all():
        raise ValueError("Invalid spectral ratio.")
    return np.array([predict(row) for row in features])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "Synthetic_Reflectance.csv")
    parser.add_argument("--out", type=Path, default=Path("predictions.csv"))
    args = parser.parse_args()
    if args.input.resolve() == args.out.resolve():
        parser.error("Choose a separate output file.")
    values = retrieve(pd.read_csv(args.input))
    pd.DataFrame({"row": np.arange(1, len(values) + 1), "predicted_NTU": values}).to_csv(
        args.out, index=False, float_format="%.8f"
    )
