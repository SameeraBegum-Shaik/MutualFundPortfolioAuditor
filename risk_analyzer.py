import pandas as pd

# Load portfolio input
portfolio = pd.read_csv("data/portfolio_input.csv")

# Allowed risk profiles
valid_profiles = ["Conservative", "Moderate", "Aggressive"]

# Get unique risk profiles
risk_profiles = portfolio["risk_profile"].dropna().unique()

print("\n===== RISK PROFILE VALIDATION =====")

if len(risk_profiles) != 1:
    print("ERROR: Please select the same risk profile for the entire portfolio.")

elif risk_profiles[0] not in valid_profiles:
    print("ERROR: Invalid risk profile.")
    print("Choose: Conservative, Moderate, or Aggressive")

else:
    risk_profile = risk_profiles[0]
    print("Selected Risk Profile:", risk_profile)
    print("Risk Profile Validation: PASS")

    if risk_profile == "Conservative":
        print("Investor Preference: Lower-risk approach")

    elif risk_profile == "Moderate":
        print("Investor Preference: Balanced approach")

    else:
        print("Investor Preference: Higher-growth approach")
