import numpy as np


def get_stats(df):
  totals = df["Total"].to_numpy()
  return {
      "Total": float(np.sum(totals)),
      "Average": round(float(np.mean(totals)), 2),
      "Max": float(np.max(totals)),
      "Min": float(np.min(totals)),
  }