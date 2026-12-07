import streamlit as st
import pandas as pd
import plotly.express as px
from portfolio_agent import ask_portfolio_agent

# Page configuration
st.set_page_config(
    page_title="Mutual Fund Portfolio Auditor",
    page_icon="📊",
    layout="wide"
)

# Load datasets
@st.cache_data
def load_data():
    funds = pd.read_csv("data/funds.csv")
    holdings = pd.read_csv("data/holdings.csv")
    portfolio = pd.read_csv("data/portfolio_input.csv")
    return funds, holdings, portfolio

funds, holdings, portfolio = load_data()

# Portfolio analysis
data = portfolio.merge(
    funds,
    on="fund_name",
    how="inner"
)

data = data.merge(
    holdings,
    on="fund_id",
    how="inner"
)

total_investment = portfolio["investment_amount"].sum()

data["stock_value"] = (
    data["investment_amount"]
    * data["weight_percent"] / 100
)

stock_analysis = data.groupby("stock_name").agg(
    exposure=("stock_value", "sum"),
    fund_count=("fund_id", "nunique")
)

sector_analysis = (
    data.groupby("sector")["stock_value"].sum()
)

overlapping_stocks = stock_analysis[
    stock_analysis["fund_count"] > 1
]

stock_shares = stock_analysis["exposure"] / total_investment
sector_shares = sector_analysis / total_investment

stock_hhi = (stock_shares ** 2).sum()
sector_hhi = (sector_shares ** 2).sum()

stock_score = (1 - stock_hhi) * 100
sector_score = (1 - sector_hhi) * 100

overlap_score = (
    1 - len(overlapping_stocks) / len(stock_analysis)
) * 100

health_score = (
    stock_score * 0.40
    + sector_score * 0.30
    + overlap_score * 0.30
)

risk_profile = portfolio["risk_profile"].iloc[0]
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
# Sidebar
st.sidebar.title("Portfolio Auditor")
st.sidebar.caption("AI-powered Mutual Fund Analysis")
page = st.sidebar.radio(
    "Navigation",
    [
        "Portfolio Input",
        "Portfolio Assistant",
        "Portfolio Overview",
        "Stock Overlap",
        "Sector Analysis",
        "Health Score",
        "Rebalancing Analysis",
        "Portfolio Impact",
        "Candidate Fund Comparison",
        "Tax Impact Estimator"
    ]
)

# Header
st.title("Mutual Fund Portfolio Auditor")
st.caption(
    "Portfolio diversification, stock overlap and risk analysis"
)

st.warning(
    "Demonstration using synthetic mock mutual fund holdings. "
    "Results are not actual fund data or investment advice."
)

# Portfolio Assistant
if page == "Portfolio Assistant":

    st.subheader("Portfolio Assistant")
    st.write(
        "Ask questions about stock overlap, sector exposure, portfolio health, "
        "holdings coverage, or rebalancing. The assistant runs the project's "
        "Python analysis tools on your saved portfolio."
    )
    st.caption("Analysis uses the project's synthetic/mock holdings dataset.")

    if "portfolio_chat_history" not in st.session_state:
        st.session_state.portfolio_chat_history = []

    for message in st.session_state.portfolio_chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_question = st.chat_input("Ask about your mutual fund portfolio...")

    if user_question:
        st.session_state.portfolio_chat_history.append(
            {"role": "user", "content": user_question}
        )
        with st.chat_message("user"):
            st.markdown(user_question)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing your portfolio..."):
                try:
                    assistant_answer = ask_portfolio_agent(
                        user_question, show_debug=False
                    )
                except Exception as error:
                    assistant_answer = (
                        "I couldn't complete that analysis. "
                        f"Error: {type(error).__name__}: {error}"
                    )
            st.markdown(assistant_answer)

        st.session_state.portfolio_chat_history.append(
            {"role": "assistant", "content": assistant_answer}
        )

    if st.button("Clear conversation"):
        st.session_state.portfolio_chat_history = []
        st.rerun()

# Portfolio Overview
elif page == "Portfolio Overview":

    st.subheader("Portfolio Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Investment",
        f"₹{total_investment:,.0f}"
    )

    col2.metric(
        "Mutual Funds",
        len(portfolio)
    )

    col3.metric(
        "Unique Stocks",
        len(stock_analysis)
    )

    col4.metric(
        "Risk Profile",
        risk_profile
    )

    st.divider()

    st.subheader("Portfolio Fund Allocation")

    fund_chart = px.pie(
        portfolio,
        values="investment_amount",
        names="fund_name",
        hole=0.45,
        title="Investment Distribution by Fund"
    )

    st.plotly_chart(fund_chart, width="stretch")

    st.subheader("Portfolio Holdings")

    st.dataframe(
        portfolio,
        width="stretch",
        hide_index=True
    )

# Stock Overlap
elif page == "Stock Overlap":

    st.subheader("Stock Overlap Analysis")

    st.metric(
        "Overlapping Stocks",
        len(overlapping_stocks)
    )

    overlap_display = overlapping_stocks.sort_values(
        "exposure",
        ascending=False
    ).head(10).reset_index()

    overlap_display["portfolio_weight"] = (
        overlap_display["exposure"] / total_investment * 100
    )

    st.dataframe(
        overlap_display,
        use_container_width=True,
        hide_index=True
    )

    overlap_chart = px.bar(
        overlap_display,
        x="stock_name",
        y="portfolio_weight",
        title="Top 10 Overlapping Stocks",
        labels={
            "stock_name": "Stock",
            "portfolio_weight": "Portfolio Weight (%)"
        }
    )

    st.plotly_chart(overlap_chart, width="stretch")

# Sector Analysis
elif page == "Sector Analysis":

    st.subheader("Sector Concentration Analysis")

    sector_display = sector_analysis.reset_index()
    sector_display.columns = ["Sector", "Exposure"]

    sector_display["Weight"] = (
        sector_display["Exposure"] / total_investment * 100
    )

    sector_chart = px.pie(
        sector_display,
        values="Weight",
        names="Sector",
        hole=0.4,
        title="Portfolio Sector Allocation"
    )

    st.plotly_chart(sector_chart, use_container_width=True)

    st.dataframe(
        sector_display.sort_values(
            "Weight",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

# Health Score
elif page == "Health Score":

    st.subheader("Portfolio Health Assessment")

    col1, col2, col3 = st.columns(3)

    col1.metric("Stock Diversification", f"{stock_score:.2f}/100")
    col2.metric("Sector Diversification", f"{sector_score:.2f}/100")
    col3.metric("Overlap Score", f"{overlap_score:.2f}/100")

    st.divider()

    st.metric(
        "Overall Portfolio Health Score",
        f"{health_score:.2f}/100"
    )

    st.progress(int(round(health_score)))

    if health_score >= 80:
        st.success("Well Diversified")
    elif health_score >= 60:
        st.info("Moderately Diversified")
    else:
        st.warning("Needs Diversification Improvement")

    st.caption(
        "Custom project heuristic; not an industry-standard rating."
    )
# Rebalancing Analysis
elif page == "Rebalancing Analysis":

    st.subheader("Risk-Based Portfolio Rebalancing")

    st.write(f"Selected Risk Profile: **{risk_profile}**")

    st.metric(
        "Total Portfolio Value",
        f"₹{total_investment:,.0f}"
    )

    target_allocation = TARGET_ALLOCATIONS[risk_profile]

    # Get fund categories
    rebalancing_data = portfolio.merge(
        funds[["fund_name", "category"]],
        on="fund_name",
        how="left"
    )

    if rebalancing_data["category"].isna().any():
        st.error("Some funds have missing category information.")

    else:

        results = []

        st.markdown("### Category-Level Allocation")

        for category, target_percent in target_allocation.items():

            category_data = rebalancing_data[
                rebalancing_data["category"] == category
            ]

            current_amount = category_data[
                "investment_amount"
            ].sum()

            current_percent = (
                current_amount / total_investment * 100
            )

            target_amount = (
                total_investment * target_percent / 100
            )

            adjustment = target_amount - current_amount

            results.append({
                "Category": category,
                "Current Weight (%)": round(current_percent, 2),
                "Target Weight (%)": target_percent,
                "Current Amount (₹)": round(current_amount, 2),
                "Target Amount (₹)": round(target_amount, 2),
                "Adjustment (₹)": round(adjustment, 2)
            })

        result_df = pd.DataFrame(results)

        st.dataframe(
            result_df,
            width="stretch",
            hide_index=True
        )

        # Fund-level allocation
        st.markdown("### Fund-Level Rebalancing")

        fund_results = []

        for category, target_percent in target_allocation.items():

            category_data = rebalancing_data[
                rebalancing_data["category"] == category
            ]

            current_amount = category_data[
                "investment_amount"
            ].sum()

            target_amount = (
                total_investment * target_percent / 100
            )

            if category_data.empty:
                fund_results.append({
                    "Category": category,
                    "Fund": "FUND SELECTION REQUIRED",
                    "Current Amount (₹)": 0,
                    "Target Amount (₹)": round(target_amount, 2),
                    "Adjustment (₹)": round(target_amount, 2)
                })

                continue

            for _, fund in category_data.iterrows():

                current = fund["investment_amount"]

                share = current / current_amount

                target = target_amount * share

                fund_results.append({
                    "Category": category,
                    "Fund": fund["fund_name"],
                    "Current Amount (₹)": round(current, 2),
                    "Target Amount (₹)": round(target, 2),
                    "Adjustment (₹)": round(target - current, 2)
                })

        fund_result_df = pd.DataFrame(fund_results)

        st.dataframe(
            fund_result_df,
            width="stretch",
            hide_index=True
        )

        st.markdown("### Allocation Comparison")

        comparison_df = result_df[
            ["Category", "Current Weight (%)", "Target Weight (%)"]
        ]

        comparison_df = comparison_df.melt(
            id_vars="Category",
            var_name="Allocation Type",
            value_name="Percentage"
        )

        comparison_chart = px.bar(
            comparison_df,
            x="Category",
            y="Percentage",
            color="Allocation Type",
            barmode="group",
            title="Current vs Target Allocation"
        )

        st.plotly_chart(
            comparison_chart,
            width="stretch"
        )

        st.info(
            "Missing fund categories require separate fund evaluation. "
            "These target allocations are illustrative project assumptions, "
            "not personalized investment recommendations."
        )

# Tax Impact Estimator
elif page == "Tax Impact Estimator":

    from datetime import date

    st.subheader("Estimated Capital Gains Tax Impact")
    st.write(
        "Estimate the tax impact of a proposed mutual fund redemption. "
        "Enter transaction-level values; the portfolio CSV does not contain "
        "purchase dates or cost basis."
    )
    st.warning(
        "Illustrative estimate only. Confirm the scheme's tax classification, "
        "purchase lots, STT eligibility, surcharge, exemptions and applicable "
        "tax provisions with a tax professional before redeeming."
    )

    with st.form("tax_estimator_form"):
        tax_fund = st.selectbox("Mutual Fund", funds["fund_name"].tolist())
        tax_category = st.selectbox(
            "Tax classification",
            [
                "Equity-oriented mutual fund (STT-eligible redemption)",
                "Specified debt mutual fund (slab-rate treatment)",
                "Other / unsure (classification needs verification)"
            ]
        )
        purchase_date = st.date_input(
            "Purchase date", value=date(2025, 1, 1), max_value=date.today()
        )
        purchase_cost = st.number_input(
            "Cost of units being redeemed (₹)", min_value=0.0, value=50000.0, step=1000.0
        )
        redemption_value = st.number_input(
            "Expected redemption value (₹)", min_value=0.0, value=60000.0, step=1000.0
        )
        other_ltcg = st.number_input(
            "Other eligible equity LTCG already realized this financial year (₹)",
            min_value=0.0, value=0.0, step=1000.0,
            help="Enter gains that already use the ₹1,25,000 annual Section 112A threshold."
        )
        slab_rate = st.number_input(
            "Applicable slab tax rate for specified debt funds (%)",
            min_value=0.0, max_value=50.0, value=20.0, step=0.5,
            help="Enter your applicable marginal tax rate; this tool does not determine your tax slab."
        )
        calculate_tax = st.form_submit_button("Estimate Tax Impact", type="primary")

    if calculate_tax:
        gain = redemption_value - purchase_cost
        try:
            one_year_anniversary = purchase_date.replace(year=purchase_date.year + 1)
        except ValueError:  # Handle a February 29 purchase date.
            one_year_anniversary = purchase_date.replace(year=purchase_date.year + 1, day=28)
        is_long_term_equity = date.today() > one_year_anniversary

        if purchase_cost <= 0 or redemption_value <= 0:
            st.error("Cost and redemption value must both be greater than zero.")
        elif gain <= 0:
            st.success(f"No positive capital gain is estimated. Capital loss: ₹{abs(gain):,.2f}.")
            st.info("Loss set-off and carry-forward rules are not calculated by this estimator.")
        elif tax_category.startswith("Equity-oriented"):
            if not is_long_term_equity:
                gain_type = "Short-term capital gain (STCG)"
                basic_tax = gain * 0.20
                rate_label = "20%"
                taxable_gain = gain
            else:
                gain_type = "Long-term capital gain (LTCG)"
                available_exemption = max(0.0, 125000.0 - other_ltcg)
                taxable_gain = max(0.0, gain - available_exemption)
                basic_tax = taxable_gain * 0.125
                rate_label = "12.5%"

            cess = basic_tax * 0.04
            estimated_tax = basic_tax + cess
            net_gain = gain - estimated_tax

            c1, c2, c3 = st.columns(3)
            c1.metric("Capital Gain", f"₹{gain:,.2f}")
            c2.metric("Estimated Tax incl. 4% cess", f"₹{estimated_tax:,.2f}")
            c3.metric("Gain after estimated tax", f"₹{net_gain:,.2f}")
            st.write(f"**Classification:** {gain_type}")
            st.write(f"**Applicable base rate:** {rate_label}")
            if gain_type.startswith("Long-term"):
                st.write(f"**Taxable LTCG after remaining annual threshold:** ₹{taxable_gain:,.2f}")
                st.caption("The ₹1,25,000 threshold is shared across eligible Section 112A gains for the financial year.")
            st.caption("Surcharge and individual-specific adjustments are excluded. Assumes STT conditions are met for the stated equity-oriented category.")

        elif tax_category.startswith("Specified debt"):
            basic_tax = gain * slab_rate / 100
            cess = basic_tax * 0.04
            estimated_tax = basic_tax + cess
            c1, c2, c3 = st.columns(3)
            c1.metric("Capital Gain", f"₹{gain:,.2f}")
            c2.metric("Estimated Tax incl. 4% cess", f"₹{estimated_tax:,.2f}")
            c3.metric("Gain after estimated tax", f"₹{gain - estimated_tax:,.2f}")
            st.write("**Classification:** Specified debt mutual fund — slab-rate estimate")
            st.caption("Assumes the units fall within the specified mutual fund rules applicable to their acquisition date and scheme composition. Entered slab rate is user-supplied; surcharge is excluded.")

        else:
            st.error(
                "Tax estimate not calculated because this scheme's classification "
                "and applicable holding-period rules have not been verified. "
                "Confirm the scheme category and acquisition date before estimating tax."
            )

    st.caption(
        "Tax assumptions for this demo: equity-oriented units held up to 12 months "
        "are modeled at 20%; units held more than 12 months at 12.5% on eligible "
        "LTCG exceeding the remaining ₹1.25 lakh annual threshold; 4% cess is added. "
        "Specified debt fund gains are modeled at the user-entered slab rate. "
        "Rules and eligibility must be verified for each scheme and transaction."
    )

# Portfolio Impact Analysis
elif page == "Portfolio Impact":

    st.subheader("Before vs After Portfolio Impact Analysis")

    st.write(
        "Compare portfolio diversification before and after "
        "adding an alternative Mid Cap fund."
    )

    st.caption(
        f"Risk Profile: {risk_profile} | "
        f"Total Investment: ₹{total_investment:,.0f}"
    )

    candidate_funds = [
        "Axis Midcap",
        "Kotak Emerging Equity"
    ]

    selected_candidate = st.selectbox(
        "Select Candidate Mid Cap Fund",
        candidate_funds
    )

    # Build current allocation
    current_allocation = dict(
        zip(
            portfolio["fund_name"],
            portfolio["investment_amount"]
        )
    )

    # Build proposed allocation using the selected risk profile
    target_categories = TARGET_ALLOCATIONS[risk_profile]

    proposed_allocation = {}

    for category, target_percent in target_categories.items():

        target_amount = (
            total_investment * target_percent / 100
        )

        if category == "Mid Cap":
            proposed_allocation[selected_candidate] = target_amount
            continue

        category_funds = portfolio.merge(
            funds[["fund_name", "category"]],
            on="fund_name",
            how="left"
        )

        category_data = category_funds[
            category_funds["category"] == category
        ]

        current_category_amount = category_data[
            "investment_amount"
        ].sum()

        if category_data.empty or current_category_amount <= 0:
            st.error(
                f"{category} fund selection is required. "
                "Impact calculation cannot be completed."
            )
            st.stop()

        for _, fund in category_data.iterrows():

            share = (
                fund["investment_amount"]
                / current_category_amount
            )

            proposed_allocation[fund["fund_name"]] = (
                target_amount * share
            )

    # Calculate portfolio exposures
    def calculate_portfolio_exposure(allocation):

        allocation_df = pd.DataFrame(
            list(allocation.items()),
            columns=["fund_name", "investment_amount"]
        )

        allocation_df = allocation_df.merge(
            funds[["fund_id", "fund_name"]],
            on="fund_name",
            how="left"
        )

        if allocation_df["fund_id"].isna().any():
            raise ValueError("Unknown fund in proposed allocation.")

        analysis_data = allocation_df.merge(
            holdings,
            on="fund_id",
            how="inner"
        )

        analysis_data["stock_value"] = (
            analysis_data["investment_amount"]
            * analysis_data["weight_percent"] / 100
        )

        stocks = (
            analysis_data.groupby("stock_name")["stock_value"].sum()
            / total_investment * 100
        )

        sectors = (
            analysis_data.groupby("sector")["stock_value"].sum()
            / total_investment * 100
        )

        return stocks, sectors

    # Calculate diversification metrics
    def calculate_portfolio_metrics(stocks, sectors):

        stock_hhi = ((stocks / 100) ** 2).sum()
        sector_hhi = ((sectors / 100) ** 2).sum()

        return {
            "stock_score": (1 - stock_hhi) * 100,
            "sector_score": (1 - sector_hhi) * 100,
            "highest_stock": stocks.max(),
            "highest_sector": sectors.max(),
            "unique_stocks": len(stocks)
        }

    try:

        before_stocks, before_sectors = (
            calculate_portfolio_exposure(current_allocation)
        )

        after_stocks, after_sectors = (
            calculate_portfolio_exposure(proposed_allocation)
        )

        before = calculate_portfolio_metrics(
            before_stocks, before_sectors
        )

        after = calculate_portfolio_metrics(
            after_stocks, after_sectors
        )

        st.divider()

        st.markdown("### Diversification Score Comparison")

        col1, col2 = st.columns(2)

        col1.metric(
            "Stock Diversification",
            f"{after['stock_score']:.2f}/100",
            f"{after['stock_score'] - before['stock_score']:+.2f}"
        )

        col2.metric(
            "Sector Diversification",
            f"{after['sector_score']:.2f}/100",
            f"{after['sector_score'] - before['sector_score']:+.2f}"
        )

        st.markdown("### Portfolio Exposure Comparison")

        comparison = pd.DataFrame({
            "Metric": [
                "Unique Stocks",
                "Highest Stock Exposure (%)",
                "Highest Sector Exposure (%)"
            ],
            "Before": [
                before["unique_stocks"],
                round(before["highest_stock"], 2),
                round(before["highest_sector"], 2)
            ],
            "After": [
                after["unique_stocks"],
                round(after["highest_stock"], 2),
                round(after["highest_sector"], 2)
            ]
        })

        st.dataframe(
            comparison,
            width="stretch",
            hide_index=True
        )

        st.divider()

        st.markdown("### Before vs After Sector Allocation")

        sector_comparison = pd.concat(
            [
                before_sectors.rename("Before"),
                after_sectors.rename("After")
            ],
            axis=1
        ).fillna(0).reset_index()

        sector_comparison.columns = [
            "Sector", "Before", "After"
        ]

        sector_long = sector_comparison.melt(
            id_vars="Sector",
            var_name="Portfolio",
            value_name="Exposure (%)"
        )

        sector_chart = px.bar(
            sector_long,
            x="Sector",
            y="Exposure (%)",
            color="Portfolio",
            barmode="group",
            title="Sector Exposure Before vs After"
        )

        st.plotly_chart(
            sector_chart,
            width="stretch"
        )

        st.markdown("### Top 5 Stock Exposure Comparison")

        stock_comparison = pd.concat(
            [
                before_stocks.rename("Before"),
                after_stocks.rename("After")
            ],
            axis=1
        ).fillna(0)

        stock_comparison["After"] = stock_comparison["After"]

        stock_comparison = (
            stock_comparison
            .sort_values("After", ascending=False)
            .head(5)
            .reset_index()
        )

        stock_comparison.columns = [
            "Stock", "Before Exposure (%)", "After Exposure (%)"
        ]

        st.dataframe(
            stock_comparison,
            width="stretch",
            hide_index=True
        )

        st.markdown("### Proposed Fund Allocation")

        proposed_df = pd.DataFrame(
            list(proposed_allocation.items()),
            columns=["Fund", "Proposed Investment (₹)"]
        )

        st.dataframe(
            proposed_df,
            width="stretch",
            hide_index=True
        )

        stock_change = (
            after["stock_score"] - before["stock_score"]
        )

        sector_change = (
            after["sector_score"] - before["sector_score"]
        )

        if stock_change > 0 and sector_change > 0:
            st.success(
                "Both stock and sector diversification scores improved."
            )
        elif stock_change > 0:
            st.info(
                "Stock diversification improved, "
                "but sector diversification did not."
            )
        elif sector_change > 0:
            st.info(
                "Sector diversification improved, "
                "but stock diversification did not."
            )
        else:
            st.warning(
                "Both diversification scores did not improve. "
                "Review the proposed allocation."
            )

        st.warning(
            "This is a hypothetical simulation using synthetic mock "
            "holdings. It is not a real investment recommendation."
        )

    except (ValueError, KeyError, ZeroDivisionError) as error:
        st.error(f"Unable to calculate portfolio impact: {error}")

# Candidate Fund Comparison
elif page == "Candidate Fund Comparison":

    st.subheader("Candidate Mutual Fund Comparison")

    st.write(
        "Compare alternative funds based on stock overlap "
        "and their impact on portfolio diversification."
    )

    candidates = ["Axis Midcap", "Kotak Emerging Equity"]

    candidate_data = funds[
        funds["fund_name"].isin(candidates)
    ]

    if len(candidate_data) != 2:
        st.error("Candidate fund data is incomplete.")

    else:

        target = TARGET_ALLOCATIONS[risk_profile]

        # Current portfolio allocation
        current_allocation = dict(
            zip(
                portfolio["fund_name"],
                portfolio["investment_amount"]
            )
        )

        portfolio_categories = portfolio.merge(
            funds[["fund_name", "category"]],
            on="fund_name",
            how="left"
        )

        # Calculate current portfolio exposure
        def get_candidate_exposure(allocation):

            allocation_df = pd.DataFrame(
                list(allocation.items()),
                columns=["fund_name", "investment_amount"]
            )

            merged = allocation_df.merge(
                funds[["fund_id", "fund_name"]],
                on="fund_name",
                how="left"
            )

            if merged["fund_id"].isna().any():
                raise ValueError("Unknown fund in allocation.")

            merged = merged.merge(
                holdings,
                on="fund_id",
                how="inner"
            )

            merged["stock_value"] = (
                merged["investment_amount"]
                * merged["weight_percent"] / 100
            )

            stock = (
                merged.groupby("stock_name")["stock_value"].sum()
                / total_investment * 100
            )

            sector = (
                merged.groupby("sector")["stock_value"].sum()
                / total_investment * 100
            )

            return stock, sector

        def get_candidate_metrics(stock, sector):

            return {
                "stock_score": (
                    1 - ((stock / 100) ** 2).sum()
                ) * 100,

                "sector_score": (
                    1 - ((sector / 100) ** 2).sum()
                ) * 100,

                "unique_stocks": len(stock),
                "highest_stock": stock.max(),
                "highest_sector": sector.max()
            }

        before_stocks, before_sectors = get_candidate_exposure(
            current_allocation
        )

        before = get_candidate_metrics(
            before_stocks, before_sectors
        )

        comparison_rows = []
        proposed_allocations = {}
        after_stock_data = {}

        for candidate in candidates:

            candidate_info = funds[
                funds["fund_name"] == candidate
            ].iloc[0]

            candidate_category = candidate_info["category"]

            if candidate_category not in target:
                st.error(
                    f"{candidate} category is not present "
                    "in the target allocation."
                )
                st.stop()

            proposed = {}

            for category, target_percent in target.items():

                target_amount = (
                    total_investment * target_percent / 100
                )

                category_funds = portfolio_categories[
                    portfolio_categories["category"] == category
                ]

                if category == candidate_category:

                    proposed[candidate] = target_amount

                elif category_funds.empty:

                    st.error(
                        f"Existing fund selection required "
                        f"for {category}."
                    )
                    st.stop()

                else:

                    current_category_amount = (
                        category_funds["investment_amount"].sum()
                    )

                    for _, fund in category_funds.iterrows():

                        share = (
                            fund["investment_amount"]
                            / current_category_amount
                        )

                        proposed[fund["fund_name"]] = (
                            target_amount * share
                        )

            # Validate proposed investment
            if abs(sum(proposed.values()) - total_investment) > 0.01:
                st.error("Proposed allocation does not match portfolio value.")
                st.stop()

            # Candidate weighted overlap
            candidate_holdings = holdings[
                holdings["fund_id"] == candidate_info["fund_id"]
            ]

            candidate_weights = (
                candidate_holdings.groupby("stock_name")[
                    "weight_percent"
                ].sum()
            )

            common_stocks = (
                set(before_stocks.index)
                & set(candidate_weights.index)
            )

            weighted_overlap = sum(
                min(
                    before_stocks[stock],
                    candidate_weights[stock]
                )
                for stock in common_stocks
            )

            # Calculate proposed portfolio metrics
            after_stocks, after_sectors = get_candidate_exposure(
                proposed
            )

            after = get_candidate_metrics(
                after_stocks, after_sectors
            )

            stock_change = (
                after["stock_score"] - before["stock_score"]
            )

            sector_change = (
                after["sector_score"] - before["sector_score"]
            )

            comparison_rows.append({
                "Candidate Fund": candidate,
                "Proposed Investment (₹)": round(
                    proposed[candidate], 2
                ),
                "Weighted Overlap (%)": round(
                    weighted_overlap, 2
                ),
                "Stock Score Change": round(
                    stock_change, 4
                ),
                "Sector Score Change": round(
                    sector_change, 4
                ),
                "Unique Stocks After": after["unique_stocks"],
                "Highest Stock Exposure (%)": round(
                    after["highest_stock"], 2
                ),
                "Highest Sector Exposure (%)": round(
                    after["highest_sector"], 2
                )
            })

            proposed_allocations[candidate] = proposed
            after_stock_data[candidate] = after

        comparison_df = pd.DataFrame(comparison_rows)

        st.divider()

        st.markdown("### Candidate Comparison Table")

        st.dataframe(
            comparison_df,
            width="stretch",
            hide_index=True
        )

        st.markdown("### Weighted Overlap Comparison")

        overlap_chart = px.bar(
            comparison_df,
            x="Candidate Fund",
            y="Weighted Overlap (%)",
            title="Weighted Stock Overlap with Existing Portfolio"
        )

        st.plotly_chart(
            overlap_chart,
            width="stretch"
        )

        st.markdown("### Diversification Impact Comparison")

        impact_df = comparison_df[
            [
                "Candidate Fund",
                "Stock Score Change",
                "Sector Score Change"
            ]
        ].melt(
            id_vars="Candidate Fund",
            var_name="Metric",
            value_name="Score Change"
        )

        impact_chart = px.bar(
            impact_df,
            x="Candidate Fund",
            y="Score Change",
            color="Metric",
            barmode="group",
            title="Change in Diversification Scores"
        )

        st.plotly_chart(
            impact_chart,
            width="stretch"
        )

        st.markdown("### Proposed Allocation")

        selected_report_fund = st.selectbox(
            "View proposed allocation for",
            candidates
        )

        allocation_df = pd.DataFrame(
            list(
                proposed_allocations[selected_report_fund].items()
            ),
            columns=["Fund", "Proposed Investment (₹)"]
        )

        st.dataframe(
            allocation_df,
            width="stretch",
            hide_index=True
        )

        st.info(
            "Weighted overlap compares existing portfolio stock "
            "exposure with the candidate fund's own stock weights. "
            "Diversification changes are calculated using the "
            "proposed allocation."
        )

        st.warning(
            "All holdings are synthetic mock data. This comparison "
            "is illustrative and is not investment advice."
        )

        # Download comparison report
        csv_data = comparison_df.to_csv(index=False)

        st.download_button(
            label="Download Candidate Comparison CSV",
            data=csv_data,
            file_name="candidate_comparison_report.csv",
            mime="text/csv"
        )

# Portfolio Input
elif page == "Portfolio Input":

    st.subheader("Create Your Mutual Fund Portfolio")

    st.write(
        "Select mutual funds, enter their investment values "
        "and choose your risk profile."
    )

    available_funds = funds["fund_name"].tolist()

    selected_funds = st.multiselect(
        "Select Mutual Funds",
        available_funds,
        default=portfolio["fund_name"].tolist()
    )

    risk_choice = st.selectbox(
        "Select Risk Profile",
        ["Conservative", "Moderate", "Aggressive"],
        index=["Conservative", "Moderate", "Aggressive"].index(
            risk_profile
        )
    )

    if not selected_funds:
        st.warning("Please select at least one mutual fund.")

    else:

        st.markdown("### Investment Details")

        with st.form("portfolio_input_form"):

            investment_values = {}
            investment_types = {}

            for fund_name in selected_funds:

                st.markdown(f"**{fund_name}**")

                existing = portfolio[
                    portfolio["fund_name"] == fund_name
                ]

                default_amount = (
                    float(existing["investment_amount"].iloc[0])
                    if not existing.empty else 10000.0
                )

                investment_values[fund_name] = st.number_input(
                    f"Current Investment Value (₹) - {fund_name}",
                    min_value=1.0,
                    value=default_amount,
                    step=1000.0,
                    key=f"amount_{fund_name}"
                )

                default_type = (
                    existing["investment_type"].iloc[0]
                    if not existing.empty else "Lump Sum"
                )

                investment_types[fund_name] = st.selectbox(
                    f"Investment Type - {fund_name}",
                    ["SIP", "Lump Sum"],
                    index=["SIP", "Lump Sum"].index(default_type),
                    key=f"type_{fund_name}"
                )

                st.divider()

            submitted = st.form_submit_button(
                "Save Portfolio",
                type="primary"
            )

        if submitted:

            new_portfolio = pd.DataFrame({
                "fund_name": list(investment_values.keys()),
                "investment_amount": list(investment_values.values()),
                "investment_type": list(investment_types.values()),
                "risk_profile": [risk_choice] * len(selected_funds)
            })

            if new_portfolio["investment_amount"].sum() <= 0:
                st.error("Total investment must be greater than zero.")

            else:

                new_portfolio.to_csv(
                    "data/portfolio_input.csv",
                    index=False
                )

                st.cache_data.clear()

                st.success("Portfolio saved successfully!")

                st.info(
                    "Your dashboard will reload using the new portfolio."
                )

                st.rerun()
