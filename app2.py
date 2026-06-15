import streamlit as st
import pandas as pd
from main import BankSystem

st.set_page_config(
    page_title="Bank Management System",
    page_icon="🏦",
    layout="wide"
)

bank = BankSystem()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.account = None

st.markdown("""
<style>
.stApp{

}

.card{
padding:25px;
border-radius:20px;
background:grey;
box-shadow:0 4px 12px rgba(0,0,0,0.1);
}

.big{
font-size:30px;
font-weight:bold;
color:#0d47a1;
}

.stButton>button{
width:100%;
height:45px;
border-radius:10px;
font-size:18px;
}
</style>
""", unsafe_allow_html=True)

st.title("🏦 Bank Management System")

menu = st.sidebar.radio(
    "Navigation",
    ["Home", "Create Account", "Login"]
)

if menu == "Home":
    st.image(
        "https://img.icons8.com/color/480/bank-building.png",
        width=200
    )

    st.markdown("""
    <div class='card'>
    <h2>Welcome to Bank Management System</h2>
    <p>
    Secure • Fast • Reliable Banking Application
    </p>
    </div>
    """, unsafe_allow_html=True)

###################################################
# CREATE ACCOUNT
###################################################

elif menu == "Create Account":

    st.header("📝 Create New Account")

    name = st.text_input("Enter Name")
    pin = st.text_input(
        "Enter 4 Digit PIN",
        type="password"
    )

    confirm = st.text_input(
        "Confirm PIN",
        type="password"
    )

    if st.button("Create Account"):

        if not name:
            st.error("Name cannot be empty")

        elif len(pin) != 4 or not pin.isdigit():
            st.error("PIN must be 4 digits")

        elif pin != confirm:
            st.error("PIN does not match")

        else:
            account = bank.create_account(
                name,
                pin
            )

            if account:
                st.success("Account Created Successfully")

                st.info(
                    f"Account Number: "
                    f"{account.get_account_number()}"
                )

###################################################
# LOGIN
###################################################

elif menu == "Login":

    st.header("🔐 Login")

    acc = st.text_input(
        "Account Number"
    )

    pin = st.text_input(
        "PIN",
        type="password"
    )

    if st.button("Login"):

        account = bank.read_account(
            acc,
            pin
        )

        if account:
            st.session_state.logged_in = True
            st.session_state.account = account
            st.rerun()

        else:
            st.error("Invalid Credentials")

###################################################
# DASHBOARD
###################################################

if st.session_state.logged_in:

    account = st.session_state.account

    st.sidebar.success(
        f"Welcome {account.get_name()}"
    )

    page = st.sidebar.radio(
        "Dashboard",
        [
            "Account Details",
            "Deposit",
            "Withdraw",
            "Transactions",
            "Update Profile",
            "Delete Account",
            "Logout"
        ]
    )

    if page == "Account Details":

        balance = bank.get_account_balance(
            account.get_account_number(),
            account.get_pin()
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Account Number",
                account.get_account_number()
            )

        with col2:
            st.metric(
                "Account Holder",
                account.get_name()
            )

        with col3:
            st.metric(
                "Balance",
                f"₹ {balance:,.2f}"
            )

    #################################################

    elif page == "Deposit":

        st.header("💰 Deposit Money")

        amount = st.number_input(
            "Amount",
            min_value=0.0
        )

        if st.button("Deposit"):

            success = bank.deposit(
                account.get_account_number(),
                account.get_pin(),
                amount
            )

            if success:
                st.success("Amount Deposited")
                st.rerun()
            else:
                st.error("Deposit Failed")

    #################################################

    elif page == "Withdraw":

        st.header("💸 Withdraw Money")

        amount = st.number_input(
            "Amount",
            min_value=0.0
        )

        if st.button("Withdraw"):

            success = bank.withdraw(
                account.get_account_number(),
                account.get_pin(),
                amount
            )

            if success:
                st.success("Withdrawal Successful")
                st.rerun()
            else:
                st.error(
                    "Insufficient Balance"
                )

    #################################################

    elif page == "Transactions":

        st.header("📄 Transaction History")

        logs = bank.get_audit_logs(
            account.get_account_number()
        )

        if logs:

            df = pd.DataFrame(logs)

            st.dataframe(
                df,
                use_container_width=True
            )

        else:
            st.info(
                "No Transaction History"
            )

    #################################################

    elif page == "Update Profile":

        st.header("✏️ Update Profile")

        new_name = st.text_input(
            "New Name"
        )

        if st.button("Update Name"):

            account.set_name(new_name)

            if bank.update_account(
                account
            ):
                st.success(
                    "Name Updated"
                )

        st.divider()

        new_pin = st.text_input(
            "New PIN",
            type="password"
        )

        if st.button("Update PIN"):

            if len(new_pin) == 4:
                account.set_pin(new_pin)

                if bank.update_account(
                    account
                ):
                    st.success(
                        "PIN Updated"
                    )
            else:
                st.error(
                    "PIN should be 4 digits"
                )

    #################################################

    elif page == "Delete Account":

        st.header(
            "⚠️ Delete Account"
        )

        confirm = st.checkbox(
            "I understand that this action cannot be undone."
        )

        if confirm:

            if st.button(
                "Delete My Account"
            ):

                success = bank.delete_account(
                    account.get_account_number(),
                    account.get_pin()
                )

                if success:
                    st.success(
                        "Account Deleted"
                    )

                    st.session_state.logged_in = False
                    st.session_state.account = None
                    st.rerun()

    #################################################

    elif page == "Logout":

        st.session_state.logged_in = False
        st.session_state.account = None
        st.rerun()