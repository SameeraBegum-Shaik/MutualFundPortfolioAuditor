# Mutual Fund Portfolio Auditor

An intelligent portfolio analysis tool that helps investors and financial advisors identify overlapping mutual fund holdings, analyze sector concentration, evaluate portfolio diversification, and explore risk-based rebalancing strategies.

## Problem Statement

Investors often invest in multiple mutual fund schemes assuming they are diversified. However, different funds may hold the same underlying stocks, resulting in hidden portfolio overlap and excessive exposure to particular companies or sectors.

Manually identifying these overlaps and planning portfolio adjustments can be time-consuming.

The Mutual Fund Portfolio Auditor automates portfolio analysis and provides actionable insights through an interactive dashboard.

## Key Features

- **Portfolio Input:** Add mutual fund schemes, investment amounts, and investment types.
- **Stock Overlap Analysis:** Identify common stocks across selected mutual funds and calculate combined exposure.
- **Sector Analysis:** Analyze portfolio allocation across different sectors.
- **Portfolio Health Score:** Evaluate diversification and concentration using a custom scoring approach.
- **Risk Profile Analysis:** Analyze portfolios based on Conservative, Moderate, and Aggressive risk profiles.
- **Rebalancing Recommendations:** Generate suggested allocation changes based on the selected risk profile.
- **Portfolio Impact Analysis:** Compare portfolio exposure before and after proposed adjustments.
- **Candidate Fund Comparison:** Evaluate alternative funds for potential portfolio improvements.
- **Tax Impact Estimator:** Estimate capital gains tax for eligible equity-oriented mutual fund redemptions using user-provided inputs.
- **Portfolio Assistant:** Use Python-based tool routing to execute portfolio analysis functions.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Dashboard | Streamlit |
| Data Processing | Pandas |
| Data Visualization | Plotly |
| Portfolio Analysis | Python |
| Development Environment | VS Code |
| Version Control | Git and GitHub |

## Project Architecture

1. User enters mutual fund portfolio details.
2. The application validates the portfolio input.
3. Fund holdings data is retrieved from the project's holdings dataset.
4. Stock overlap and sector exposure are calculated.
5. Portfolio health and risk analysis are performed.
6. The rebalancing engine generates suggested allocation changes.
7. The dashboard presents results, comparisons, and portfolio insights.

## Project Structure

```text
MutualFundPortfolioAuditor/
│
├── data/
│   ├── funds.csv
│   ├── holdings.csv
│   ├── sectors.csv
│   └── portfolio_input.csv
│
├── main.py
├── dashboard.py
├── portfolio_agent.py
├── portfolio_input.py
├── overlap_calculator.py
├── sector_analyzer.py
├── health_audit.py
├── portfolio_health_score.py
├── risk_analyzer.py
├── rebalancing_engine.py
├── candidate_fund_evaluator.py
├── portfolio_impact_analyzer.py
├── candidate_comparison_report.py
├── ai_explainer.py
├── validation.py
├── README.md
└── requirements.txt
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/SameeraBegum-Shaik/MutualFundPortfolioAuditor.git
```

### 2. Navigate to the project folder

```bash
cd MutualFundPortfolioAuditor
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
venv\Scripts\Activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run dashboard.py
```

The application will open in your browser.

## Dataset and Limitations

This project currently uses a **synthetic mock mutual fund holdings dataset** for demonstration and testing.

- Holdings are illustrative and should not be treated as actual current fund holdings.
- Portfolio health scores and rebalancing recommendations use custom analytical assumptions.
- Tax estimates are illustrative and are not a substitute for professional tax advice.
- The application does not guarantee investment returns or provide personalized regulated financial advice.

## Future Enhancements

- Integration with reliable, up-to-date mutual fund holdings data sources.
- Automated portfolio import from Consolidated Account Statements (CAS).
- More advanced portfolio optimization techniques.
- Improved tax calculations for different mutual fund categories.
- Deployment as a publicly accessible web application.

## Intended Users

- Independent Financial Advisors (IFAs)
- Wealth Management Associates
- Mutual Fund Investors
- Financial Research Analysts

## Author

**Sameera Begum Shaik**

GitHub: [SameeraBegum-Shaik](https://github.com/SameeraBegum-Shaik)

---

*Built as an AI-assisted financial portfolio analysis project.*