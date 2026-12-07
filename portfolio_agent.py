import time

from overlap_calculator import calculate_overlap
from sector_analyzer import calculate_sector_analysis
from health_audit import generate_health_audit
from portfolio_health_score import calculate_portfolio_health_score
from rebalancing_engine import generate_rebalancing_analysis



TOOL_FUNCTIONS = {
    "calculate_overlap": calculate_overlap,
    "calculate_sector_analysis": calculate_sector_analysis,
    "generate_health_audit": generate_health_audit,
    "calculate_portfolio_health_score": calculate_portfolio_health_score,
    "generate_rebalancing_analysis": generate_rebalancing_analysis,
}

def _run_tool(tool_name, arguments=None):
    """Execute one registered Python analysis function and measure its time."""
    function = TOOL_FUNCTIONS.get(tool_name)

    if function is None:
        return {"error": f"Tool '{tool_name}' is not registered."}, 0.0

    if arguments not in (None, {}):
        return {"error": f"{tool_name} does not accept arguments."}, 0.0

    started = time.perf_counter()
    try:
        result = function()
    except Exception as error:
        result = {"error": f"{type(error).__name__}: {error}"}

    return result, time.perf_counter() - started


def _money(value):
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return str(value)


def _percent(value):
    try:
        return f"{float(value):.2f}%"
    except (TypeError, ValueError):
        return str(value)


def _format_overlap(result):
    if result.get("error"):
        return f"Overlap calculation failed: {result['error']}"

    rows = result.get("overlapping_stocks") or result.get("top_10") or []
    if not rows:
        return "No overlapping stocks were found in the current portfolio."

    # "Highest overlap" means held by the largest number of funds.
    rows = sorted(
        rows,
        key=lambda row: int(row.get("fund_count", 0)),
        reverse=True,
    )
    highest_count = int(rows[0].get("fund_count", 0))
    highest_rows = [row for row in rows if int(row.get("fund_count", 0)) == highest_count]

    lines = [
        f"**Stocks with the highest overlap** (held by {highest_count} funds):"
    ]
    for row in highest_rows:
        name = row.get("stock_name", "Unknown stock")
        weight = row.get("portfolio_weight")
        exposure = row.get("total_exposure")
        details = []
        if weight is not None:
            details.append(f"{_percent(weight)} of portfolio")
        if exposure is not None:
            details.append(f"exposure {_money(exposure)}")
        suffix = f" — {', '.join(details)}" if details else ""
        lines.append(f"- {name}{suffix}")

    lines.append("\nHoldings are from the project's synthetic/mock dataset.")
    return "\n".join(lines)


def _format_sectors(result):
    if result.get("error"):
        return f"Sector analysis failed: {result['error']}"

    sectors = result.get("sectors", [])
    if not sectors:
        return "No sector exposure data was returned."

    sectors = sorted(
        sectors,
        key=lambda row: float(row.get("sector_weight", 0)),
        reverse=True,
    )
    lines = [
        "**Portfolio sector exposure**",
        f"Total investment: {_money(result.get('total_investment', 0))}",
    ]
    for row in sectors:
        lines.append(
            f"- {row.get('sector', 'Unknown')}: "
            f"{_money(row.get('total_exposure', 0))} "
            f"({_percent(row.get('sector_weight', 0))}); "
            f"{row.get('stock_count', 0)} stocks"
        )

    largest = sectors[0]
    lines.append(
        f"\nLargest sector: **{largest.get('sector')}** "
        f"({_percent(largest.get('sector_weight', 0))})."
    )
    lines.append("Holdings are from the project's synthetic/mock dataset.")
    return "\n".join(lines)


def _format_health_audit(result):
    if result.get("error"):
        return f"Portfolio audit failed: {result['error']}"

    lines = [
        "**Portfolio health audit**",
        f"- Total investment: {_money(result.get('total_investment', 0))}",
        f"- Unique stocks: {result.get('unique_stocks', 'N/A')}",
        f"- Overlapping stocks: {result.get('overlapping_stock_count', 'N/A')}",
        f"- Holdings coverage: {_percent(result.get('coverage_percent', 0))}",
        f"- Largest stock exposure: {result.get('largest_stock', 'N/A')} "
        f"({_money(result.get('largest_stock_exposure', 0))})",
        f"- Largest sector exposure: {result.get('largest_sector', 'N/A')} "
        f"({_money(result.get('largest_sector_exposure', 0))})",
    ]

    if result.get("coverage_sufficient") is True:
        lines.append("\nHoldings coverage is sufficient for this project's audit.")
    elif result.get("coverage_sufficient") is False:
        lines.append("\nWarning: holdings coverage is below the project's 95% threshold.")

    lines.append("Holdings are from the project's synthetic/mock dataset.")
    return "\n".join(lines)


def _format_health_score(result):
    if result.get("error"):
        return f"Health score calculation failed: {result['error']}"

    return "\n".join([
        "**Portfolio health score**",
        f"- Overall score: **{float(result.get('health_score', 0)):.2f}/100**",
        f"- Status: **{result.get('status', 'N/A')}**",
        f"- Stock diversification: {float(result.get('stock_score', 0)):.2f}",
        f"- Sector diversification: {float(result.get('sector_score', 0)):.2f}",
        f"- Overlap score: {float(result.get('overlap_score', 0)):.2f}",
        f"- Unique stocks: {result.get('unique_stocks', 'N/A')}",
        f"- Overlapping stocks: {result.get('overlapping_stocks', 'N/A')}",
        f"- Total sectors: {result.get('total_sectors', 'N/A')}",
        "\nNote: This is a project-specific heuristic, not an industry-standard rating. "
        "Holdings are from the project's synthetic/mock dataset.",
    ])


def _format_rebalancing(result):
    if result.get("error"):
        return f"Rebalancing analysis failed: {result['error']}"

    lines = [
        "**Illustrative portfolio rebalancing analysis**",
        f"- Risk profile: {result.get('risk_profile', 'N/A')}",
        f"- Total investment: {_money(result.get('total_investment', 0))}",
    ]

    for category in result.get("categories", []):
        lines.append(
            f"\n**{category.get('category', 'Unknown')}**"
            f"\n- Current: {_percent(category.get('current_percent', 0))}"
            f"\n- Target: {_percent(category.get('target_percent', 0))}"
            f"\n- Adjustment: {_money(category.get('adjustment', 0))}"
        )

        if category.get("fund_selection_required"):
            lines.append("- Fund selection required for this category.")

        for fund in category.get("funds", []):
            lines.append(
                f"- {fund.get('fund_name')}: current {_money(fund.get('current_amount', 0))}, "
                f"illustrative target {_money(fund.get('target_amount', 0))}, "
                f"adjustment {_money(fund.get('adjustment', 0))}"
            )

    if result.get("notice"):
        lines.append(f"\n**Notice:** {result['notice']}")

    lines.append(
        "\nThis is an illustrative project analysis, not personalized financial advice."
    )
    return "\n".join(lines)


FORMATTERS = {
    "calculate_overlap": _format_overlap,
    "calculate_sector_analysis": _format_sectors,
    "generate_health_audit": _format_health_audit,
    "calculate_portfolio_health_score": _format_health_score,
    "generate_rebalancing_analysis": _format_rebalancing,
}


def _detect_tools(question):
    """Detect clear user intents and return the required Python tool names."""
    q = question.lower()
    selected = []

    score_terms = (
        "health score", "portfolio score", "diversification score",
        "component score", "score of my portfolio",
    )
    rebalance_terms = (
        "rebalance", "rebalancing", "target allocation",
        "allocation adjustment", "risk profile allocation",
    )
    sector_terms = (
        "sector", "industry exposure", "sector concentration",
        "sector allocation",
    )
    overlap_terms = (
        "overlap", "common stocks", "stocks held by multiple",
        "stocks common to", "highest overlap", "most funds hold",
    )
    audit_terms = (
        "portfolio audit", "health audit", "overall portfolio",
        "portfolio summary", "holdings coverage", "coverage",
        "largest stock", "largest sector", "unique stocks",
        "overlapping stock count",
    )

    if any(term in q for term in score_terms):
        selected.append("calculate_portfolio_health_score")

    if any(term in q for term in rebalance_terms):
        selected.append("generate_rebalancing_analysis")

    if any(term in q for term in sector_terms):
        selected.append("calculate_sector_analysis")

    if any(term in q for term in overlap_terms):
        selected.append("calculate_overlap")

    if any(term in q for term in audit_terms):
        selected.append("generate_health_audit")

    # Handle simple direct questions such as "show my health" or
    # "is my portfolio diversified?" without triggering an unrelated tool.
    if not selected and any(
        term in q for term in (
            "portfolio health", "is my portfolio diversified",
            "how diversified", "health of my portfolio",
        )
    ):
        selected.append("calculate_portfolio_health_score")

    # Preserve order while removing duplicates.
    return list(dict.fromkeys(selected))


def ask_portfolio_agent(question, show_debug=True):
    """Route supported portfolio questions and return a formatted answer.

    Set show_debug=False when calling from the Streamlit interface.
    """
    question = question.strip()
    if not question:
        print("Assistant: Please enter a question.")
        return None

    started = time.perf_counter()
    selected_tools = _detect_tools(question)

    if not selected_tools:
        answer = (
            "I can help with stock overlap, sector exposure, portfolio audit, "
            "health score, and rebalancing. Please ask about one of these "
            "portfolio analyses."
        )
        print(f"\\nAssistant: {answer}\\n")
        return answer

    print("\\n[Python tool routing]")
    answers = []

    for tool_name in selected_tools:
        if show_debug:
            print(f"[Executing: {tool_name}]")
        result, elapsed = _run_tool(tool_name)
        if show_debug:
            print(f"[Python time: {elapsed:.4f} sec]")

        formatter = FORMATTERS[tool_name]
        answers.append(formatter(result))

    answer = "\\n\\n".join(answers)
    total_elapsed = time.perf_counter() - started

    print(f"\\nAssistant: {answer}")
    print(f"\\n[Timing] Python tools: {total_elapsed:.4f} sec\\n")
    return answer


if __name__ == "__main__":
    print("\n===== MUTUAL FUND PORTFOLIO AUDIT AGENT =====")
    print("Ask questions about your mutual fund portfolio.")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("You: ").strip()
        if question.lower() == "exit":
            print("Assistant: Goodbye!")
            break
        if question:
            ask_portfolio_agent(question)
