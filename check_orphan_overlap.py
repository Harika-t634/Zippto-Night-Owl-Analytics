import pandas as pd
r=pd.read_csv(r"D:\Zippto_Night_Owl_Analytics\orders.csv")
c=pd.read_csv(r"D:\Zippto_Night_Owl_Analytics\customers.csv")
orphan=~r["customer_id"].isin(c["customer_id"])
print("orphan total",int(orphan.sum()))
print("orphan test overlap",int((orphan & r["is_test"].fillna(False).astype(bool)).sum()))
