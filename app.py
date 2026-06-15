import streamlit as st
import pandas as pd
import plotly.express as px
from main import BankSystem

st.set_page_config(
    page_title="Bank Management System",
    page_icon="🏦",
    layout="wide"
)

bank = BankSystem()

# ---------- CSS ----------
st.markdown("""
<style>

.main {
    background-color: #f5f7fa;
}

.hero {
    padding:20px;
    border-radius:20px;
    background:linear-gradient(135deg,#1e3c72,#2a5298);
    color:white;
    text-align:center;
}

.card {
    padding:20px;
    border-radius:15px;
    background:white;
    box-shadow:0 4px 10px rgba(0,0,0,0.1);
}

.metric-box {
    padding:15px;
    border-radius:12px;
    background:#ffffff;
    box-shadow:0 2px 8px rgba(0,0,0,.15);
    text-align:center;
}

</style>
""", unsafe_allow_html=True)

# ---------- Session ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "account" not in st.session_state:
    st.session_state.account = None

# ---------- Landing ----------
if not st.session_state.logged_in:

    st.markdown("""
    <div class='hero'>
    <h1>🏦 Bank Management System</h1>
    <h3>Python + PostgreSQL + Streamlit</h3>
    <p>Banking Dashboard</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["Login", "Create Account"])

    # LOGIN
    with tab1:
        st.markdown(
            "<h2 style='font-size:38px;'>🔐 Login</h2>",
            unsafe_allow_html=True
        )

        acc = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")

        if st.button("Login", use_container_width=True):

            account = bank.read_account(acc, pin)

            if account:
                st.session_state.logged_in = True
                st.session_state.account = account
                st.rerun()
            else:
                st.error("Invalid Credentials")

    # CREATE ACCOUNT
    with tab2:
        st.markdown(
            "<h2 style='font-size:38px;'>📝 Create New Account</h2>",
            unsafe_allow_html=True
        )
        name = st.text_input("Full Name")
        pin = st.text_input("Create PIN", type="password")
        confirm = st.text_input("Confirm PIN", type="password")

        if st.button("Create Account", use_container_width=True):

            if pin != confirm:
                st.error("PIN mismatch")

            elif len(pin) != 4:
                st.error("PIN must be 4 digits")

            else:

                account = bank.create_account(name, pin)

                if account:
                    st.success("Account Created Successfully")

                    st.info(
                        f"Account Number: {account.get_account_number()}"
                    )

# ---------- Dashboard ----------
else:

    account = st.session_state.account

    st.sidebar.title("🏦 Banking Menu")

    menu = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Deposit",
            "Withdraw",
            "History",
            "Update Profile",
            "Delete Account"
        ]
    )

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.account = None
        st.rerun()

    # Dashboard
    if menu == "Dashboard":

        balance = bank.get_account_balance(
            account.get_account_number(),
            account.get_pin()
        )

        st.title("📊 Dashboard")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Account Number",
            account.get_account_number()
        )

        c2.metric(
            "Customer",
            account.get_name()
        )

        c3.metric(
            "Balance",
            f"${balance:,.2f}"
        )

        logs = bank.get_audit_logs(
            account.get_account_number()
        )

        if logs:

            deposits = sum(
                float(x["amount"])
                for x in logs
                if "deposited" in x["action"].lower()
            )

            withdrawals = sum(
                float(x["amount"])
                for x in logs
                if "withdrawn" in x["action"].lower()
            )

            df = pd.DataFrame(
                {
                    "Type":["Deposit","Withdraw"],
                    "Amount":[deposits,withdrawals]
                }
            )

            fig = px.pie(
                df,
                values="Amount",
                names="Type",
                title="Transaction Distribution"
            )

            st.plotly_chart(fig, use_container_width=True)

    # Deposit
    elif menu == "Deposit":

        st.title("💰 Deposit Money")

        amount = st.number_input(
            "Amount",
            min_value=1.0
        )

        if st.button("Deposit"):

            if bank.deposit(
                account.get_account_number(),
                account.get_pin(),
                amount
            ):
                st.success("Deposit Successful")
            else:
                st.error("Failed")

    # Withdraw
    elif menu == "Withdraw":

        st.title("💸 Withdraw Money")

        amount = st.number_input(
            "Amount",
            min_value=1.0
        )

        if st.button("Withdraw"):

            if bank.withdraw(
                account.get_account_number(),
                account.get_pin(),
                amount
            ):
                st.success("Withdrawal Successful")
            else:
                st.error("Insufficient Balance")

    # History
    elif menu == "History":

        st.title("📜 Transaction History")

        logs = bank.get_audit_logs(
            account.get_account_number()
        )

        if logs:
            st.dataframe(pd.DataFrame(logs))
        else:
            st.info("No Transactions Found")

    # Update
    elif menu == "Update Profile":

        st.title("✏️ Update Profile")

        new_name = st.text_input(
            "New Name",
            value=account.get_name()
        )

        if st.button("Update Name"):

            account.set_name(new_name)

            if bank.update_account(account):
                st.success("Updated Successfully")

    # Delete
    elif menu == "Delete Account":

        st.title("⚠️ Delete Account")

        confirm = st.text_input(
            "Type DELETE to confirm"
        )

        pin = st.text_input(
            "PIN",
            type="password"
        )

        if st.button("Delete"):

            if confirm == "DELETE":

                if bank.delete_account(
                    account.get_account_number(),
                    pin
                ):
                    st.success("Account Deleted")
                    st.session_state.logged_in = False
                    st.rerun()
                else:
                    st.error("Wrong PIN")