import streamlit as st
import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta

# -----------------------------
# MOCK DATABASE (Replace with API)
# -----------------------------
BOND_DB = {
    "IN1234567890": {
        "issuer": "Govt Bond A",
        "coupon_rate": 0.0725,  # 7.25%
        "face_value": 1000,
        "frequency": 2,  # semi-annual
        "maturity_date": "2030-12-31",
        "issue_date": "2020-01-01"
    },
    "IN0987654321": {
        "issuer": "Corp Bond B",
        "coupon_rate": 0.085,
        "face_value": 1000,
        "frequency": 1,  # annual
        "maturity_date": "2028-06-30",
        "issue_date": "2018-06-30"
    }
}

# -----------------------------
# FETCH FUNCTION (Replaceable)
# -----------------------------
def get_bond_data(isin):
    return BOND_DB.get(isin, None)

# -----------------------------
# GENERATE CASHFLOW SCHEDULE
# -----------------------------
def generate_cashflows(bond):
    issue_date = datetime.strptime(bond["issue_date"], "%Y-%m-%d")
    maturity_date = datetime.strptime(bond["maturity_date"], "%Y-%m-%d")

    freq = bond["frequency"]
    coupon_rate = bond["coupon_rate"]
    face_value = bond["face_value"]

    months = int(12 / freq)
    payment_date = issue_date + relativedelta(months=months)

    cashflows = []

    while payment_date <= maturity_date:
        interest = face_value * coupon_rate / freq

        cashflows.append({
            "Date": payment_date.strftime("%Y-%m-%d"),
            "Interest": round(interest, 2),
            "Principal": face_value if payment_date == maturity_date else 0
        })

        payment_date += relativedelta(months=months)

    return pd.DataFrame(cashflows)

# -----------------------------
# STREAMLIT UI
# -----------------------------
st.set_page_config(page_title="Bond Interest Calculator", layout="wide")

st.title("📊 Bond Interest & Coupon Schedule App")

isin_input = st.text_input("Enter ISIN Number", "")

if st.button("Get Bond Details"):

    bond = get_bond_data(isin_input)

    if bond is None:
        st.error("❌ ISIN not found. Add to database or integrate API.")
    else:
        st.success(f"✅ Bond Found: {bond['issuer']}")

        st.write("### Bond Details")
        st.json(bond)

        df = generate_cashflows(bond)

        st.write("### 📅 Coupon Payment Schedule")
        st.dataframe(df, use_container_width=True)

        total_interest = df["Interest"].sum()

        st.write(f"### 💰 Total Expected Interest: {round(total_interest, 2)}")

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download CSV", csv, "cashflows.csv", "text/csv")

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
st.caption("Extend with real ISIN APIs for production use.")
