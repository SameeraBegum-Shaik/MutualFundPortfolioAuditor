
import pandas as pd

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


def generate_rebalancing_analysis():

    funds = pd.read_csv("data/funds.csv")
    portfolio = pd.read_csv("data/portfolio_input.csv")

    if portfolio.empty:
        raise ValueError("Portfolio is empty.")

    if portfolio["investment_amount"].isna().any():
        raise ValueError("Investment amount contains missing values.")

    if (portfolio["investment_amount"] < 0).any():
        raise ValueError("Investment amount cannot be negative.")

    profiles = portfolio["risk_profile"].dropna().unique()

    if len(profiles) != 1:
        raise ValueError("Provide exactly one risk profile.")

    risk_profile = profiles[0]

    if risk_profile not in TARGET_ALLOCATIONS:
        raise ValueError("Invalid risk profile.")

    data = portfolio.merge(
        funds[["fund_name", "category"]],
        on="fund_name",
        how="left",
        validate="many_to_one"
    )

    if data["category"].isna().any():
        raise ValueError("Unknown mutual fund found in portfolio.")

    total_investment = data["investment_amount"].sum()

    if total_investment <= 0:
        raise ValueError("Total investment must be greater than zero.")

    target_allocation = TARGET_ALLOCATIONS[risk_profile]

    category_results = []

    for category, target_percent in target_allocation.items():

        category_data = data[data["category"] == category]

        current_amount = category_data["investment_amount"].sum()
        current_percent = current_amount / total_investment * 100

        target_amount = total_investment * target_percent / 100
        difference = target_amount - current_amount

        fund_results = []

        for _, fund in category_data.iterrows():

            fund_current = fund["investment_amount"]

            share = (
                fund_current / current_amount
                if current_amount > 0 else 0
            )

            fund_target = target_amount * share

            fund_results.append({
                "fund_name": fund["fund_name"],
                "current_amount": float(fund_current),
                "target_amount": float(fund_target),
                "adjustment": float(fund_target - fund_current)
            })

        category_results.append({
            "category": category,
            "current_percent": float(current_percent),
            "target_percent": float(target_percent),
            "current_amount": float(current_amount),
            "target_amount": float(target_amount),
            "adjustment": float(difference),
            "fund_selection_required": bool(category_data.empty),
            "funds": fund_results
        })

    return {
        "risk_profile": risk_profile,
        "total_investment": float(total_investment),
        "categories": category_results,
        "notice": (
            "Targets are illustrative project assumptions. "
            "Missing categories require separate fund evaluation. "
            "No automatic buy/sell recommendation is generated."
        )
    }


if __name__ == "__main__":

    result = generate_rebalancing_analysis()

    print("\n===== PROFESSIONAL REBALANCING ANALYSIS =====")
    print("Risk Profile:", result["risk_profile"])
    print(f"Total Investment: Rs. {result['total_investment']:,.2f}")

    for category in result["categories"]:

        print(f"\nCategory: {category['category']}")
        print(f"Current Allocation: {category['current_percent']:.2f}%")
        print(f"Target Allocation: {category['target_percent']:.2f}%")
        print(f"Adjustment: Rs. {category['adjustment']:,.2f}")

        if category["fund_selection_required"]:
            print("Status: FUND SELECTION REQUIRED")

        for fund in category["funds"]:
            print(f"\nFund: {fund['fund_name']}")
            print(f"Current: Rs. {fund['current_amount']:,.2f}")
            print(f"Target: Rs. {fund['target_amount']:,.2f}")
            print(f"Adjustment: Rs. {fund['adjustment']:,.2f}")

    print("\n===== IMPORTANT NOTICE =====")
    print(result["notice"])
