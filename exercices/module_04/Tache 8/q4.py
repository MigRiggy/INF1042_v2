import pandas as pd

df = pd.read_csv("basket.csv")

top_salaries = df.nlargest(10, "salary")

print(top_salaries[["Team", "salary"]])