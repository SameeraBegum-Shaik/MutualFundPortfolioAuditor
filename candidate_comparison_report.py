
import pandas as pd

# Load datasets
funds = pd.read_csv("data/funds.csv")
holdings = pd.read_csv("data/holdings.csv")
portfolio = pd.read_csv("data/portfolio_input.csv")

TARGET_ALLOCATIONS = {
    "Conservative": {
        "Large Cap": 50,
        "Flexi Cap": 30,
        "Mid Cap": 15,
        "Small Cap": 5
    },
    "Moderate": {
        "Large Cap": 40,
        "Flexi Cap": 30,
        "Mid Cap": 20,
        "Small Cap": 10
    },
    "Aggressive": {
        "Large Cap": 25,
        "Flexi Cap": 25,
        "Mid Cap": 25,
        "Small Cap": 25
    }
}

CANDIDATES = ["Axis Midcap", "Kotak Emerging Equity"]

# Validate input
if portfolio.empty:
    raise ValueError("Portfolio is empty.")

if portfolio["investment_amount"].isna().any():
    raise ValueError("Missing investment amounts.")

if (portfolio["investment_amount"] <= 0).any():
    raise ValueError("Investment amounts must be positive.")

profiles = portfolio["risk_profile"].dropna().unique()

if len(profiles) != 1 or profiles[0] not in TARGET_ALLOCATIONS:
    raise ValueError("Invalid or inconsistent risk profile.")

risk_profile = profiles[0]
total_investment = portfolio["investment_amount"].sum()

# Attach fund categories
portfolio_data = portfolio.merge(
    funds[["fund_id", "fund_name", "category"]],
    on="fund_name",
    how="left",
    validate="many_to_one"
)

if portfolio_data["fund_id"].isna().any():
    raise ValueError("Unknown fund in portfolio.")

if not holdings["weight_percent"].between(0, 100).all():
    raise ValueError("Invalid holdings weightage.")

# Calculate portfolio stock and sector exposure
def calculate_exposure(allocation):

    allocation_df = pd.DataFrame(
        allocation.items(),
        columns=["fund_name", "investment_amount"]
    )

    data = allocation_df.merge(
        funds[["fund_id", "fund_name", "category"]],
        on="fund_name",
        how="left",
        validate="one_to_one"
    )

    if data["fund_id"].isna().any():
        raise ValueError("Unknown fund in proposed allocation.")

    data = data.merge(holdings, on="fund_id", how="inner")

    data["stock_value"] = (
        data["investment_amount"] *
        data["weight_percent"] / 100
    )

    stock = (
        data.groupby("stock_name")["stock_value"].sum()
        / total_investment * 100
    )

    sector = (
        data.groupby("sector")["stock_value"].sum()
        / total_investment * 100
    )

    return stock, sector


# Calculate diversification metrics
def calculate_metrics(stock, sector):

    stock_hhi = ((stock / 100) ** 2).sum()
    sector_hhi = ((sector / 100) ** 2).sum()

    return {
        "stock_score": (1 - stock_hhi) * 100,
        "sector_score": (1 - sector_hhi) * 100,
        "unique_stocks": len(stock),
        "highest_stock": stock.max(),
        "highest_sector": sector.max()
    }


# Current portfolio exposure
current_allocation = dict(
    zip(portfolio_data["fund_name"],
        portfolio_data["investment_amount"])
)

before_stocks, before_sectors = calculate_exposure(
    current_allocation
)

before = calculate_metrics(before_stocks, before_sectors)

# Existing portfolio stock weights for overlap calculation
existing_stock_weights = before_stocks

target = TARGET_ALLOCATIONS[risk_profile]
report_rows = []

for candidate in CANDIDATES:

    candidate_info = funds[funds["fund_name"] == candidate]

    if candidate_info.empty:
        raise ValueError(f"Candidate not found: {candidate}")

    candidate_category = candidate_info.iloc[0]["category"]

    if candidate_category not in target:
        raise ValueError("Candidate category has no target allocation.")

    if candidate in current_allocation:
        raise ValueError("Candidate is already in the portfolio.")

    # Build proposed allocation using category targets
    proposed = {}

    for category, target_percent in target.items():

        category_funds = portfolio_data[
            portfolio_data["category"] == category
        ]

        target_amount = total_investment * target_percent / 100

        if category == candidate_category:
            # Candidate fills the missing category
            proposed[candidate] = target_amount

        elif not category_funds.empty:
            current_category_amount = (
                category_funds["investment_amount"].sum()
            )

            for _, fund in category_funds.iterrows():
                share = (
                    fund["investment_amount"] /
                    current_category_amount
                )

                proposed[fund["fund_name"]] = (
                    target_amount * share
                )

    # Verify allocation total
    if abs(sum(proposed.values()) - total_investment) > 0.01:
        raise ValueError("Proposed allocation does not equal total investment.")

    # Candidate weighted overlap
    candidate_holdings = holdings[
        holdings["fund_id"] == candidate_info.iloc[0]["fund_id"]
    ]

    candidate_weights = (
        candidate_holdings.groupby("stock_name")["weight_percent"].sum()
    )

    common_stocks = (
        set(existing_stock_weights.index)
        & set(candidate_weights.index)
    )

    weighted_overlap = sum(
        min(
            existing_stock_weights[stock],
            candidate_weights[stock]
        )
        for stock in common_stocks
    )

    # After-rebalancing analysis
    after_stocks, after_sectors = calculate_exposure(proposed)
    after = calculate_metrics(after_stocks, after_sectors)

    stock_change = after["stock_score"] - before["stock_score"]
    sector_change = after["sector_score"] - before["sector_score"]

    # Transparent comparison observations
    if stock_change > 0 and sector_change > 0:
        observation = "Both diversification metrics improved"
    elif stock_change > 0:
        observation = "Stock diversification improved; sector score declined"
    elif sector_change > 0:
        observation = "Sector diversification improved; stock score declined"
    else:
        observation = "No improvement in both diversification metrics"

    report_rows.append({
        "Candidate Fund": candidate,
        "Risk Profile": risk_profile,
        "Proposed Investment": proposed[candidate],
        "Weighted Overlap Percent": weighted_overlap,
        "Stock Score Before": before["stock_score"],
        "Stock Score After": after["stock_score"],
        "Stock Score Change": stock_change,
        "Sector Score Before": before["sector_score"],
        "Sector Score After": after["sector_score"],
        "Sector Score Change": sector_change,
        "Unique Stocks After": after["unique_stocks"],
        "Highest Stock Exposure": after["highest_stock"],
        "Highest Sector Exposure": after["highest_sector"],
        "Observation": observation
    })

# Generate comparison report
report = pd.DataFrame(report_rows)

report = report.sort_values(
    by="Candidate Fund"
)

report.to_csv(
    "candidate_comparison_report.csv",
    index=False
)

# Display report
print("\n===== PROFESSIONAL CANDIDATE COMPARISON REPORT =====")
print("Risk Profile:", risk_profile)
print(f"Total Portfolio: Rs. {total_investment:,.2f}")

print("\n", report.to_string(index=False))

print("\n===== REPORT GENERATED =====")
print("File: candidate_comparison_report.csv")
print("Data Source: Synthetic mock holdings")
print("Purpose: Illustrative portfolio comparison only")
