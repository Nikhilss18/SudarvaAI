
from datasets import load_dataset
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

DATASET_NAME = "bitext/Bitext-customer-support-llm-chatbot-training-dataset"

print("Downloading customer support dataset...")

dataset = load_dataset(DATASET_NAME)

print("\nDataset loaded successfully!")
print(dataset)

train_data = dataset["train"]

df = train_data.to_pandas()

output_path = DATA_DIR / "customer_support.csv"
df.to_csv(output_path, index=False)

print("\nDataset saved successfully!")
print("Rows:", len(df))
print("Columns:", df.columns.tolist())
print("File:", output_path.resolve())

print("\nFirst five records:")
print(df.head())
