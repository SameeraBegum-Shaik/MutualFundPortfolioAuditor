import pandas as pd

# Load datasets
funds = pd.read_csv("data/funds.csv")
holdings = pd.read_csv("data/holdings.csv")
portfolio = pd.read_csv("data/portfolio_input.csv")

# Moderate target allocation for this simulation
TARGET_ALLOCATION = {
    "ICICI Bluechip": 40000,
    "HDFC Flexi Cap": 30000,
    "SBI Small Cap": 10000
}

CANDIDATE_FUNDS = [
    "Axis Midcap",
    "Kotak Emerging Equity"
]

TOTAL_INVESTMENT = portfolio["investment_amount"].sum()

# Validate portfolio and target values
if TOTAL_INVESTMENT <= 0:
    raise ValueError("Total investment must be greater than zero.")

CANDIDATE_INVESTMENT = 20000

if sum(TARGET_ALLOCATION.values()) + CANDIDATE_INVESTMENT != TOTAL_INVESTMENT:
    raise ValueError("Target allocation must equal total investment.")

# Get current stock and sector exposures
def calculate_exposure(allocation):

    fund_data = pd.DataFrame(
        allocation.items(),
        columns=["fund_name", "investment_amount"]
    )

    fund_data = fund_data.merge(
        funds[["fund_id", "fund_name"]],
        on="fund_name",
        how="left",
        validate="one_to_one"
    )

    if fund_data["fund_id"].isna().any():
        raise ValueError("Unknown fund found.")

    data = fund_data.merge(
        holdings,
        on="fund_id",
        how="inner"
    )

    data["stock_value"] = (
        data["investment_amount"]
        * data["weight_percent"] / 100
    )

    stock_exposure = (
        data.groupby("stock_name")["stock_value"].sum()
        / TOTAL_INVESTMENT * 100
    )

    sector_exposure = (
        data.groupby("sector")["stock_value"].sum()
        / TOTAL_INVESTMENT * 100
    )

    return stock_exposure, sector_exposure


# Calculate diversification metrics
def calculate_metrics(stock_exposure, sector_exposure):

    stock_hhi = ((stock_exposure / 100) ** 2).sum()
    sector_hhi = ((sector_exposure / 100) ** 2).sum()

    stock_score = (1 - stock_hhi) * 100
    sector_score = (1 - sector_hhi) * 100

    return {
        "stock_score": stock_score,
        "sector_score": sector_score,
        "highest_stock": stock_exposure.max(),
        "highest_sector": sector_exposure.max(),
        "unique_stocks": len(stock_exposure),
        "total_sectors": len(sector_exposure)
    }


# Existing portfolio allocation
current_allocation = dict(
    zip(portfolio["fund_name"], portfolio["investment_amount"])
)

# Calculate before-rebalancing exposure
before_stocks, before_sectors = calculate_exposure(
    current_allocation
)

before_metrics = calculate_metrics(
    before_stocks, before_sectors
)

print("\n===== PORTFOLIO BEFORE REBALANCING =====")
print(f"Stock Diversification Score: {before_metrics['stock_score']:.2f}")
print(f"Sector Diversification Score: {before_metrics['sector_score']:.2f}")
print(f"Unique Stocks: {before_metrics['unique_stocks']}")
print(f"Highest Stock Exposure: {before_metrics['highest_stock']:.2f}%")
print(f"Highest Sector Exposure: {before_metrics['highest_sector']:.2f}%")


# Evaluate each candidate fund
for candidate in CANDIDATE_FUNDS:

    proposed_allocation = TARGET_ALLOCATION.copy()

    # Add the candidate with a target allocation of Rs. 20,000
    proposed_allocation[candidate] = 20000

    after_stocks, after_sectors = calculate_exposure(
        proposed_allocation
    )

    after_metrics = calculate_metrics(
        after_stocks, after_sectors
    )

    print("\n========================================")
    print("CANDIDATE:", candidate)
    print("========================================")

    print("\nStock Diversification:")
    print(f"Before: {before_metrics['stock_score']:.2f}")
    print(f"After:  {after_metrics['stock_score']:.2f}")

    print("\nSector Diversification:")
    print(f"Before: {before_metrics['sector_score']:.2f}")
    print(f"After:  {after_metrics['sector_score']:.2f}")

    print("\nPortfolio Comparison:")
    print(f"Unique Stocks Before: {before_metrics['unique_stocks']}")
    print(f"Unique Stocks After: {after_metrics['unique_stocks']}")

    print(f"Highest Stock Exposure Before: {before_metrics['highest_stock']:.2f}%")
    print(f"Highest Stock Exposure After: {after_metrics['highest_stock']:.2f}%")

    print(f"Highest Sector Exposure Before: {before_metrics['highest_sector']:.2f}%")
    print(f"Highest Sector Exposure After: {after_metrics['highest_sector']:.2f}%")

    stock_change = (
        after_metrics["stock_score"] - before_metrics["stock_score"]
    )

    sector_change = (
        after_metrics["sector_score"] - before_metrics["sector_score"]
    )

    print("\n===== IMPACT SUMMARY =====")
    print(f"Stock Diversification Change: {stock_change:+.2f}")
    print(f"Sector Diversification Change: {sector_change:+.2f}")

    if stock_change > 0 and sector_change > 0:
        print("Impact: Both stock and sector diversification improved.")
    elif stock_change > 0:
        print("Impact: Stock diversification improved.")
    elif sector_change > 0:
        print("Impact: Sector diversification improved.")
    else:
        print("Impact: No overall improvement in both metrics.")

    print("\nTop 5 Stock Exposures After Rebalancing:")
    print(after_stocks.sort_values(ascending=False).head(5).round(2))

    print("\nSector Exposures After Rebalancing:")
    print(after_sectors.sort_values(ascending=False).round(2))


print("\n===== PORTFOLIO IMPACT ANALYSIS COMPLETED =====")
print("All results use synthetic mock holdings.")
