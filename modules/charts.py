import matplotlib.pyplot as plt


def create_bar_chart(category_data):
  fig, ax = plt.subplots(figsize=(7, 4))
  category_data.plot(kind="bar", color="skyblue", edgecolor="black", ax=ax)
  ax.set_title("Category-Wise Shopping Expenses")
  ax.set_xlabel("Category")
  ax.set_ylabel("Amount(Rs)")
  ax.tick_params(axis="x", rotation=0)
  plt.tight_layout()
  return fig


def create_pie_chart(category_data):
  fig, ax = plt.subplots(figsize=(6, 4))
  category_data.plot(kind="pie", autopct="%1.1f%%", startangle=90, ax=ax)
  ax.set_title("Category Percentage Share")
  ax.set_ylabel("")
  plt.tight_layout()
  return fig    