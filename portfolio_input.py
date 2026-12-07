import pandas as pd

# Load available mutual funds
funds = pd.read_csv("data/funds.csv")

# Load investor portfolio
portfolio = pd.read_csv("data/portfolio_input.csv")

# Validate fund names
for fund in portfolio["fund_name"]:
    if fund not in funds["fund_name"].values:
        print("Invalid fund:", fund)
    else:
        print("Valid fund:", fund)

# Calculate total investment
total = portfolio["investment_amount"].sum()

print("\n===== INVESTOR PORTFOLIO =====")
print(portfolio)

print("\nTotal Investment: Rs.", total)
print("\nPortfolio input processed successfully!")
