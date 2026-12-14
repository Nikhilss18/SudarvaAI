
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

DATA_PATH = Path("data/customer_support.csv")
OUTPUT_DIR = Path("reports/eda")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH)

print("=" * 60)
print("SUDARVA AI - EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# 1. Dataset overview
print("\n1. DATASET SHAPE")
print(df.shape)

print("\n2. COLUMN NAMES")
print(df.columns.tolist())

print("\n3. DATA TYPES")
print(df.dtypes)

print("\n4. FIRST FIVE RECORDS")
print(df.head())

# 2. Missing values
print("\n5. MISSING VALUES")
print(df.isnull().sum())

# 3. Duplicate records
print("\n6. DUPLICATE RECORDS")
print(df.duplicated().sum())

# 4. Category distribution
print("\n7. CATEGORY DISTRIBUTION")
print(df["category"].value_counts())

# 5. Intent distribution
print("\n8. INTENT DISTRIBUTION")
print(df["intent"].value_counts())

# 6. Unique values
print("\n9. UNIQUE VALUES")
print("Categories:", df["category"].nunique())
print("Intents:", df["intent"].nunique())

# 7. Text length analysis
df["instruction_length"] = df["instruction"].fillna("").str.split().str.len()

print("\n10. CUSTOMER MESSAGE LENGTH")
print(df["instruction_length"].describe())

# 8. Category chart
plt.figure(figsize=(12, 6))
df["category"].value_counts().plot(kind="bar")
plt.title("Customer Support Category Distribution")
plt.xlabel("Category")
plt.ylabel("Number of Records")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "category_distribution.png")
plt.close()

# 9. Intent chart
plt.figure(figsize=(14, 8))
df["intent"].value_counts().plot(kind="bar")
plt.title("Customer Support Intent Distribution")
plt.xlabel("Intent")
plt.ylabel("Number of Records")
plt.xticks(rotation=75, ha="right")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "intent_distribution.png")
plt.close()

# 10. Message length chart
plt.figure(figsize=(10, 5))
sns.histplot(df["instruction_length"], bins=30, kde=True)
plt.title("Customer Message Length Distribution")
plt.xlabel("Number of Words")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "message_length.png")
plt.close()

print("\nEDA COMPLETED SUCCESSFULLY!")
print("Charts saved in:", OUTPUT_DIR.resolve())
