
import pandas as pd


def generate_health_audit():

    # Load datasets
    funds = pd.read_csv("data/funds.csv")
    holdings = pd.read_csv("data/holdings.csv")
    portfolio = pd.read_csv("data/portfolio_input.csv")

    if portfolio.empty:
        raise ValueError("Portfolio is empty.")

    total_investment = portfolio["investment_amount"].sum()

    if total_investment <= 0:
        raise ValueError("Total investment must be greater than zero.")

    # Match selected funds
    selected_funds = portfolio.merge(
        funds,
        on="fund_name",
        how="inner",
        validate="many_to_one"
    )

    if len(selected_funds) != len(portfolio):
        raise ValueError("Unknown mutual fund found in portfolio.")

    # Retrieve holdings
    data = selected_funds.merge(
        holdings,
        on="fund_id",
        how="inner"
    )

    if data.empty:
        raise ValueError("No holdings found for selected funds.")

    # Calculate stock exposure
    data["stock_value"] = (
        data["investment_amount"]
        * data["weight_percent"] / 100
    )

    # Calculate holdings coverage
    coverage = (
        data.groupby("fund_id")
        .apply(
            lambda x: (
                x["investment_amount"].iloc[0]
                * x["weight_percent"].sum() / 100
            ),
            include_groups=False
        )
        .sum()
    )

    coverage_percent = (
        coverage / total_investment
    ) * 100

    # Stock analysis
    stock_analysis = data.groupby(
        "stock_name"
    ).agg(
        fund_count=("fund_id", "nunique"),
        exposure=("stock_value", "sum")
    ).reset_index()

    unique_stocks = len(stock_analysis)

    overlapping_stocks = stock_analysis[
        stock_analysis["fund_count"] > 1
    ]

    # Sector analysis
    sector_analysis = data.groupby(
        "sector"
    )["stock_value"].sum().sort_values(
        ascending=False
    )

    # Largest stock exposure
    largest_stock = stock_analysis.sort_values(
        "exposure",
        ascending=False
    ).iloc[0]

    # Largest sector exposure
    largest_sector = sector_analysis.idxmax()

    # Return structured results
    return {
        "total_investment": float(total_investment),
        "unique_stocks": int(unique_stocks),
        "overlapping_stock_count": int(len(overlapping_stocks)),
        "coverage_percent": float(coverage_percent),
        "largest_stock": largest_stock["stock_name"],
        "largest_stock_exposure": float(largest_stock["exposure"]),
        "largest_sector": largest_sector,
        "largest_sector_exposure": float(sector_analysis.max()),
        "coverage_sufficient": bool(coverage_percent >= 95)
    }


if __name__ == "__main__":

    result = generate_health_audit()

    print("\n========== PORTFOLIO HEALTH AUDIT ==========")

    print(f"Total Investment: Rs. {result['total_investment']:,.2f}")
    print(f"Unique Stocks: {result['unique_stocks']}")
    print(f"Overlapping Stocks: {result['overlapping_stock_count']}")
    print(f"Holdings Coverage: {result['coverage_percent']:.2f}%")

    print(f"\nHighest Stock Exposure: {result['largest_stock']}")
    print(f"Largest Stock Investment: Rs. {result['largest_stock_exposure']:,.2f}")

    print(f"\nHighest Sector Exposure: {result['largest_sector']}")
    print(f"Largest Sector Investment: Rs. {result['largest_sector_exposure']:,.2f}")

    if not result["coverage_sufficient"]:
        print("\nWARNING: Incomplete holdings data.")
        print("Final portfolio health score is not available.")
    else:
        print("\nHoldings coverage is sufficient for further audit.")

    print("\n============================================")
