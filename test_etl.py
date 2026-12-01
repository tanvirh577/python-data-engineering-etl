import pandas as pd

# সরাসরি ডিকশনারি থেকে স্যাম্পল ডাটা তৈরি (ইন্টারনেট লাগবে না)
raw_data = [
    {"id": 1, "name": "Rahim Uddin", "role": "Data Engineer"},
    {"id": 2, "name": "Karim Hasan", "role": "Data Analyst"},
    {"id": 3, "name": "Nusrat Jahan", "role": "ML Engineer"},
]

df = pd.DataFrame(raw_data)
df["name"] = df["name"].str.upper()

print("প্রসেস করা ডাটা:")
print(df)

df.to_csv("local_users.csv", index=False)
print("\nসফল! ডাটা 'local_users.csv' ফাইলে সেভ হয়েছে।")
