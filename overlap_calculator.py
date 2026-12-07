# 
import pandas as pd


def calculate_overlap():

    # Load datasets
    funds = pd.read_csv("data/funds.csv")
    holdings = pd.read_csv("data/holdings.csv")
    portfolio = pd.read_csv("data/portfolio_input.csv")

    if portfolio.empty:
        raise ValueError("Portfolio is empty.")

    total_investment = portfolio["investment_amount"].sum()

    if total_investment <= 0:
        raise ValueError("Total investment must be greater than zero.")

    # Match investor funds with database
    selected_funds = portfolio.merge(
        funds,
        on="fund_name",
        how="inner"
    )

    # Retrieve holdings
    portfolio_holdings = selected_funds.merge(
        holdings,
        on="fund_id",
        how="inner"
    )

    # Calculate stock investment value
    portfolio_holdings["stock_value"] = (
        portfolio_holdings["investment_amount"]
        * portfolio_holdings["weight_percent"] / 100
    )

    # Group common stocks
    overlap = portfolio_holdings.groupby(
        ["stock_name", "sector"]
    ).agg(
        fund_count=("fund_id", "nunique"),
        total_exposure=("stock_value", "sum")
    ).reset_index()

    # Calculate combined portfolio weight
    overlap["portfolio_weight"] = (
        overlap["total_exposure"] / total_investment
    ) * 100

    # Keep stocks held by multiple funds
    overlapping_stocks = overlap[
        overlap["fund_count"] > 1
    ].sort_values(
        by="portfolio_weight",
        ascending=False
    )

    # Return structured results
    return {
        "total_investment": float(total_investment),
        "overlapping_stocks": overlapping_stocks.to_dict(
            orient="records"
        ),
        "top_10": overlapping_stocks.head(10).to_dict(
            orient="records"
        )
    }


# Run independently when this file is executed
if __name__ == "__main__":

    results = calculate_overlap()

    print("\n===== OVERLAPPING STOCKS =====")

    print(pd.DataFrame(
        results["overlapping_stocks"]
    ).to_string(index=False))

    print("\n===== TOP 10 OVERLAPPING STOCKS =====")

    print(pd.DataFrame(
        results["top_10"]
    ).to_string(index=False))
