import pandas as pd


def calculate_portfolio_health_score():
    """
    Calculate the project-specific portfolio health score.

    The score combines:
      - Stock diversification: 40%
      - Sector diversification: 30%
      - Overlap score: 30%

    Returns a dictionary containing the component scores, final score,
    classification, and supporting counts.
    """

    # Load datasets
    funds = pd.read_csv("data/funds.csv")
    holdings = pd.read_csv("data/holdings.csv")
    portfolio = pd.read_csv("data/portfolio_input.csv")

    # Match investor funds
    selected_funds = portfolio.merge(
        funds,
        on="fund_name",
        how="inner"
    )

    # Retrieve complete holdings
    data = selected_funds.merge(
        holdings,
        on="fund_id",
        how="inner"
    )

    total_investment = portfolio["investment_amount"].sum()

    if total_investment <= 0:
        raise ValueError("Total portfolio investment must be greater than zero.")

    if data.empty:
        raise ValueError(
            "No holdings matched the selected funds. Check the fund names "
            "in data/portfolio_input.csv."
        )

    # Calculate stock exposure
    data["stock_value"] = (
        data["investment_amount"] * data["weight_percent"] / 100
    )

    # Calculate exposure by stock
    stock_analysis = data.groupby("stock_name").agg(
        exposure=("stock_value", "sum"),
        fund_count=("fund_id", "nunique")
    )

    # Calculate stock portfolio weights
    stock_shares = stock_analysis["exposure"] / total_investment

    # Stock diversification using HHI
    stock_hhi = (stock_shares ** 2).sum()
    stock_score = (1 - stock_hhi) * 100

    # Calculate sector exposure
    sector_analysis = data.groupby("sector")["stock_value"].sum()
    sector_shares = sector_analysis / total_investment

    # Sector diversification using HHI
    sector_hhi = (sector_shares ** 2).sum()
    sector_score = (1 - sector_hhi) * 100

    # Calculate overlapping stocks
    unique_stocks = len(stock_analysis)
    overlapping_stocks = stock_analysis[
        stock_analysis["fund_count"] > 1
    ]

    overlap_ratio = (
        len(overlapping_stocks) / unique_stocks
        if unique_stocks else 0
    )
    overlap_score = (1 - overlap_ratio) * 100

    # Combined portfolio health score
    health_score = (
        stock_score * 0.40
        + sector_score * 0.30
        + overlap_score * 0.30
    )

    # Classification
    if health_score >= 80:
        status = "Well Diversified"
    elif health_score >= 60:
        status = "Moderately Diversified"
    else:
        status = "Needs Diversification Improvement"

    return {
        "stock_score": stock_score,
        "sector_score": sector_score,
        "overlap_score": overlap_score,
        "health_score": health_score,
        "status": status,
        "unique_stocks": unique_stocks,
        "overlapping_stocks": len(overlapping_stocks),
        "total_sectors": len(sector_analysis),
        "total_investment": total_investment,
    }


if __name__ == "__main__":
    result = calculate_portfolio_health_score()

    print("\n===== PORTFOLIO HEALTH SCORE =====")
    print(f"Stock Diversification Score: {result['stock_score']:.2f}")
    print(f"Sector Diversification Score: {result['sector_score']:.2f}")
    print(f"Overlap Score: {result['overlap_score']:.2f}")

    print("\n--------------------------------")
    print(f"Portfolio Health Score: {result['health_score']:.2f}/100")
    print(f"Portfolio Status: {result['status']}")
    print("--------------------------------")

    print("\n===== ANALYSIS SUMMARY =====")
    print("Unique Stocks:", result["unique_stocks"])
    print("Overlapping Stocks:", result["overlapping_stocks"])