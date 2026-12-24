def category_summary(df):
  return df.groupby("category")["total"].sum().sort_values(ascending=False)


def store_summary(df):
  return df.groupby("store")["total"].sum().sort_values(ascending=False)