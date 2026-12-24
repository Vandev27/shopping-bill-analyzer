import csv
from pathlib import Path

CSV_PATH = Path("data/bills.csv")


def save_bill_to_csv(date, store, item, category, qty, unit_price):
  CSV_PATH.parent.mkdir(exist_ok=True)
  file_exists = CSV_PATH.exists()

  with open(CSV_PATH, mode="a", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    if not file_exists:
      writer.writerow(["date", "store", "item", "category", "qty", "unit_price"])
    writer.writerow([date, store, item, category, qty, unit_price])