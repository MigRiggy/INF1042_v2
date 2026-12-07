import pandas as pd

df = pd.read_csv("basket.csv")

positions = df["position"].value_counts()

print(positions)