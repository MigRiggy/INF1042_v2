import pandas as pd

df = pd.read_csv("basket.csv")

country_counts = df.groupby(["Team", "country"]).size().unstack(fill_value=0)

print(country_counts)