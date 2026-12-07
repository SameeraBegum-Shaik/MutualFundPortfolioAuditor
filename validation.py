import pandas as pd

holdings = pd.read_csv("data/holdings.csv")
funds = pd.read_csv("data/funds.csv")

print("\n===== DATASET VALIDATION =====")

# Check total weightage for every fund
weightage = holdings.groupby("fund_id")["weight_percent"].sum()

print("\nFund Weightage:")

for fund_id, total in weightage.items():
    status = "PASS" if abs(total - 100) < 0.01 else "FAIL"
    print(f"{fund_id}: {total}% - {status}")

# Check duplicate stock entries
duplicates = holdings.duplicated(
    subset=["fund_id", "stock_name"]
)

print("\nDuplicate Records:", duplicates.sum())

# Check missing values
print("\nMissing Values:")
print(holdings.isnull().sum())

# Check invalid weightage
invalid = holdings[
    (holdings["weight_percent"] < 0) |
    (holdings["weight_percent"] > 100)
]

print("\nInvalid Weightage Records:", len(invalid))

# Check unknown fund IDs
unknown_funds = set(holdings["fund_id"]) - set(funds["fund_id"])

print("Unknown Fund IDs:", unknown_funds)

# Final result
if (
    (weightage.sub(100).abs() < 0.01).all()
    and duplicates.sum() == 0
    and holdings.isnull().sum().sum() == 0
    and len(invalid) == 0
    and len(unknown_funds) == 0
):
    print("\nDATASET VALIDATION SUCCESSFUL!")
else:
    print("\nDATASET VALIDATION FAILED!")
