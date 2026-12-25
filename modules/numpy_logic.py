import numpy as np


def get_stats(df):
  totals = df["total"].to_numpy()
  return {
      "total": float(np.sum(totals)),
      "average": round(float(np.mean(totals)), 2),
      "max": float(np.max(totals)),
      "min": float(np.min(totals)),
  }