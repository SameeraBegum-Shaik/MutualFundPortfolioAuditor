import pandas as pd

# Load datasets
funds = pd.read_csv("data/funds.csv")
holdings = pd.read_csv("data/holdings.csv")
portfolio = pd.read_csv("data/portfolio_input.csv")

# Merge existing portfolio with fund details
existing_funds = portfolio.merge(
    funds[["fund_id", "fund_name", "category"]],
    on="fund_name",
    how="inner"
)

total_investment = existing_funds["investment_amount"].sum()

if total_investment <= 0:
    raise ValueError("Total investment must be greater than zero.")

# Get existing portfolio holdings
existing_holdings = existing_funds.merge(
    holdings,
    on="fund_id",
    how="inner"
)

# Calculate portfolio stock exposure
existing_holdings["stock_value"] = (
    existing_holdings["investment_amount"]
    * existing_holdings["weight_percent"] / 100
)

portfolio_stock_weights = (
    existing_holdings.groupby("stock_name")["stock_value"].sum()
    / total_investment * 100
)

# Identify candidate Mid Cap funds
candidate_funds = funds[
    (funds["category"] == "Mid Cap") &
    (~funds["fund_id"].isin(existing_funds["fund_id"]))
]

print("\n===== WEIGHTED CANDIDATE FUND EVALUATION =====")

for _, candidate in candidate_funds.iterrows():

    candidate_holdings = holdings[
        holdings["fund_id"] == candidate["fund_id"]
    ].copy()

    candidate_stock_weights = (
        candidate_holdings.groupby("stock_name")["weight_percent"].sum()
    )

    # Calculate weighted overlap
    common_stocks = (
        set(portfolio_stock_weights.index)
        & set(candidate_stock_weights.index)
    )

    weighted_overlap = sum(
        min(
            portfolio_stock_weights[stock],
            candidate_stock_weights[stock]
        )
        for stock in common_stocks
    )

    print("\n--------------------------------")
    print("Candidate Fund:", candidate["fund_name"])
    print("Category:", candidate["category"])
    print("Unique Stocks:", len(candidate_stock_weights))
    print("Common Stocks:", len(common_stocks))

    print(f"Weighted Overlap Score: {weighted_overlap:.2f}%")

    # Display common stock comparison
    print("\n===== STOCK-WISE COMPARISON =====")

    for stock in sorted(common_stocks):

        portfolio_weight = portfolio_stock_weights[stock]
        candidate_weight = candidate_stock_weights[stock]

        overlap_contribution = min(
            portfolio_weight,
            candidate_weight
        )

        print(f"\nStock: {stock}")
        print(f"Existing Portfolio Weight: {portfolio_weight:.2f}%")
        print(f"Candidate Fund Weight: {candidate_weight:.2f}%")
        print(f"Overlap Contribution: {overlap_contribution:.2f}%")

    # Sector distribution
    sector_distribution = (
        candidate_holdings.groupby("sector")["weight_percent"].sum()
    )

    print("\n===== SECTOR DISTRIBUTION =====")

    for sector, weight in sector_distribution.items():
        print(f"{sector}: {weight:.2f}%")

print("\n===== WEIGHTED EVALUATION COMPLETED =====")
print("Note: Results use synthetic mock holdings.")
