
import pandas as pd


def calculate_sector_analysis():

    # Load datasets
    funds = pd.read_csv("data/funds.csv")
    holdings = pd.read_csv("data/holdings.csv")
    portfolio = pd.read_csv("data/portfolio_input.csv")

    if portfolio.empty:
        raise ValueError("Portfolio is empty.")

    total_investment = portfolio["investment_amount"].sum()

    if total_investment <= 0:
        raise ValueError("Total investment must be greater than zero.")

    # Match user portfolio with fund database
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

    # Calculate investment in each stock
    portfolio_holdings["stock_value"] = (
        portfolio_holdings["investment_amount"]
        * portfolio_holdings["weight_percent"] / 100
    )

    # Group investments by sector
    sector_analysis = portfolio_holdings.groupby(
        "sector"
    ).agg(
        total_exposure=("stock_value", "sum"),
        stock_count=("stock_name", "nunique")
    ).reset_index()

    # Calculate sector weightage
    sector_analysis["sector_weight"] = (
        sector_analysis["total_exposure"]
        / total_investment
    ) * 100

    # Sort sectors by exposure
    sector_analysis = sector_analysis.sort_values(
        by="sector_weight",
        ascending=False
    )

    # Return structured results
    return {
        "total_investment": float(total_investment),
        "sectors": sector_analysis.to_dict(orient="records")
    }


if __name__ == "__main__":

    results = calculate_sector_analysis()

    print("\n===== SECTOR CONCENTRATION REPORT =====")

    print(pd.DataFrame(
        results["sectors"]
    ).to_string(index=False))

    print("\nTotal Investment: Rs.", results["total_investment"])
