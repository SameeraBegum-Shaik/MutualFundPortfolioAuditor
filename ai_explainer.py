from overlap_calculator import calculate_overlap
from sector_analyzer import calculate_sector_analysis
from health_audit import generate_health_audit
from rebalancing_engine import generate_rebalancing_analysis
from portfolio_health_score import calculate_portfolio_health_score


def generate_portfolio_explanation():
    # Run the analysis modules
    overlap_result = calculate_overlap()
    sector_result = calculate_sector_analysis()
    health_result = generate_health_audit()
    rebalancing_result = generate_rebalancing_analysis()
    score_result = calculate_portfolio_health_score()

    explanation = []

    # 1. Portfolio overview
    total = health_result["total_investment"]

    explanation.append("PORTFOLIO OVERVIEW")
    explanation.append(
        f"Your total portfolio investment is Rs. {total:,.2f}."
    )
    explanation.append(
        f"Your portfolio contains {health_result['unique_stocks']} "
        "unique stocks."
    )

    # 2. Stock overlap analysis
    explanation.append("\nSTOCK OVERLAP ANALYSIS")
    top_stocks = overlap_result["top_10"]

    if top_stocks:
        for stock in top_stocks[:5]:
            explanation.append(
                f"{stock['stock_name']} appears in "
                f"{stock['fund_count']} funds, with a combined "
                f"portfolio weight of "
                f"{stock['portfolio_weight']:.2f}%."
            )
    else:
        explanation.append("No overlapping stocks were identified.")

    # 3. Sector analysis
    explanation.append("\nSECTOR CONCENTRATION")
    sectors = sector_result["sectors"]

    if sectors:
        highest_sector = sectors[0]
        explanation.append(
            f"{highest_sector['sector']} is the largest sector, "
            f"accounting for "
            f"{highest_sector['sector_weight']:.2f}% "
            "of the portfolio."
        )

    # 4. Portfolio health audit
    explanation.append("\nPORTFOLIO HEALTH AUDIT")
    explanation.append(
        f"Unique stocks: {health_result['unique_stocks']}"
    )
    explanation.append(
        f"Overlapping stocks: "
        f"{health_result['overlapping_stock_count']}"
    )
    explanation.append(
        f"Holdings data coverage: "
        f"{health_result['coverage_percent']:.2f}%"
    )

    if not health_result["coverage_sufficient"]:
        explanation.append(
            "Warning: Holdings data coverage is insufficient "
            "for a reliable final audit."
        )

    # 5. Numerical portfolio health score
    explanation.append("\nPORTFOLIO HEALTH SCORE")
    explanation.append(
        f"Stock diversification score: "
        f"{score_result['stock_score']:.2f}/100"
    )
    explanation.append(
        f"Sector diversification score: "
        f"{score_result['sector_score']:.2f}/100"
    )
    explanation.append(
        f"Overlap score: {score_result['overlap_score']:.2f}/100"
    )
    explanation.append(
        f"Overall portfolio health score: "
        f"{score_result['health_score']:.2f}/100"
    )
    explanation.append(
        f"Portfolio status: {score_result['status']}"
         )

    # 6. Rebalancing analysis
    explanation.append("\nREBALANCING ANALYSIS")
    explanation.append(
        f"Selected risk profile: "
        f"{rebalancing_result['risk_profile']}"
    )

    for category in rebalancing_result["categories"]:
        explanation.append(
            f"{category['category']}: Current allocation "
            f"{category['current_percent']:.2f}%, "
            f"target allocation "
            f"{category['target_percent']:.2f}%."
        )

        if category["fund_selection_required"]:
            explanation.append(
                f"Fund selection is required for "
                f"{category['category']}."
            )

    # 7. Important disclaimer
    explanation.append("\nIMPORTANT NOTICE")
    explanation.append(
        "This project uses synthetic mutual fund holdings "
        "for demonstration purposes."
    )
    explanation.append(
        "The portfolio health score is a project-specific heuristic "
        "based on stock diversification (40%), sector diversification "
        "(30%), and overlap score (30%). It is not an industry-standard "
        "rating or a guarantee of investment performance."
    )
    explanation.append(
        "Target allocations are illustrative project assumptions, "
        "not personalized investment recommendations."
    )

    return "\n".join(explanation)


if __name__ == "__main__":
    report = generate_portfolio_explanation()

    print("\n========== AI PORTFOLIO AUDIT ==========\n")
    print(report)
    print("\n========================================")
