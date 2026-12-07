
import pandas as pd

# Load mutual fund database
funds = pd.read_csv("data/funds.csv")

# Load stock holdings database
holdings = pd.read_csv("data/holdings.csv")

# Load sector information
sectors = pd.read_csv("data/sectors.csv")

print("\n===== MUTUAL FUND DATABASE =====")
print(funds)

print("\n===== STOCK HOLDINGS =====")
print(holdings)

print("\n===== SECTOR INFORMATION =====")
print(sectors)

print("\nTotal Mutual Funds:", len(funds))
print("Total Holdings Records:", len(holdings))
print("Unique Stocks:", holdings["stock_name"].nunique())

print("\nDatabase loaded successfully!")