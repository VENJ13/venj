import pandas as pd

data = {"nom": ["A", "B", "C"], "note": [12, 15, 10]}
df = pd.DataFrame(data)

print(df)
print(df["note"].mean())