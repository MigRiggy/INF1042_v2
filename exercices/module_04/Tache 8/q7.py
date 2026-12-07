import pandas as pd

df = pd.read_csv("basket.csv")

df["total_points"] = df["ppg"] * df["games played"]

df = df[df["total_points"] > 0]

df["cost_per_point"] = df["salary"] / df["total_points"]

top_5 = df.sort_values("cost_per_point", ascending=False).head(5)

print(top_5[["Player", "Team", "total_points", "salary", "cost_per_point"]])